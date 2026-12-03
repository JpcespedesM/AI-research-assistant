import argparse
import os
from datetime import datetime
from dotenv import load_dotenv
from extractor import extract_job_info
from eval import compare_skills, normalize_text
from language import spanish_metrics
import json
import time

load_dotenv()

TUNING = ("samples", "expected")
NEW = ("samples_test", "expected_tests")
DATASETS = {"tuning": [TUNING], "new": [NEW], "all": [TUNING, NEW]}

def parse_args():
    parser = argparse.ArgumentParser(description="Evaluate the job extraction prompt on a dataset.")
    parser.add_argument("--dataset", choices=DATASETS, default="tuning",
                        help="job offers to evaluate (default: %(default)s)")
    return parser.parse_args()

def open_json_file(directory, filename):
    with open(f"{directory}/{filename}.json", "r", encoding="utf-8") as f:
        return json.load(f)

def create_json_file(filename, data):
    os.makedirs("results", exist_ok=True)
    with open(f"results/{filename}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def skills_metrics(predicted, expected):
    compared = compare_skills(predicted, expected)
    return {
        "precision": compared["precision"],
        "recall": compared["recall"],
        "f1": compared["f1_score"],
        "false_positives": compared["false_positives"],
        "false_negatives": compared["false_negatives"],
    }

def compare_field(predicted, expected):
    if isinstance(predicted, str) and isinstance(expected, str):
        correct = normalize_text(predicted) == normalize_text(expected)
    else:
        correct = predicted == expected
    return {"predicted": predicted, "expected": expected, "correct": correct}

def mean(values):
    return sum(values) / len(values) if values else None

def summarize(offers):
    summaries = [offer["summary"] for offer in offers]
    return {
        "f1_mean": mean([s["f1_mean"] for s in summaries if s["f1_mean"] is not None]),
        **{
            key: sum(s[key] for s in summaries)
            for key in ("failed_runs", "spanish_skills", "raw_skills", "runs_with_spanish")
        },
    }

args = parse_args()

gemini_api_key = os.getenv("GEMINI_API_KEY")
if gemini_api_key is None:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

prompt_version = "extract_v4"
RUNS_PER_OFFER = 3
PAUSE_SECONDS = 5
system_prompt = open(f"prompts/{prompt_version}.txt", "r", encoding="utf-8").read()
used_model = "gemini-3.1-flash-lite"

start_time = datetime.now()
offers = {}
first_call = True

for samples_dir, expected_dir in DATASETS[args.dataset]:
    for filename in sorted(os.listdir(samples_dir)):
        if not filename.endswith(".txt"):
            continue
        offer_name = f"{samples_dir}/{filename[:-4]}"
        prompt = open(f"{samples_dir}/{filename}", "r", encoding="utf-8").read()
        expected = open_json_file(expected_dir, filename[:-4])
        expected_skills = expected["required_skills"]

        runs = []
        for run_number in range(1, RUNS_PER_OFFER + 1):
            if not first_call:
                time.sleep(PAUSE_SECONDS)
            first_call = False
            try:
                job_info, raw_skills = extract_job_info(prompt, gemini_api_key, system_prompt, used_model)
                required_skills = [skill.name for skill in job_info.required_skills]
                nice_to_have = [skill.name for skill in job_info.nice_to_have]
                run = skills_metrics(required_skills, expected_skills)
                run["nice_to_have"] = skills_metrics(nice_to_have, expected["nice_to_have"])
                run["fields"] = {
                    field: compare_field(getattr(job_info, field), expected[field])
                    for field in ("job_title", "enterprise", "seniority", "remote")
                }
                run["spanish_skills"] = spanish_metrics(raw_skills)
                runs.append(run)
                print(f"{offer_name} run {run_number}/{RUNS_PER_OFFER}: f1={run['f1']:.2f} spanish={run['spanish_skills']['count']}")
            except Exception as e:
                runs.append({"error": str(e)})
                print(f"{offer_name} run {run_number}/{RUNS_PER_OFFER}: error: {e}")

        f1_values = [r["f1"] for r in runs if "error" not in r]
        offers[offer_name] = {
            "samples_dir": samples_dir,
            "runs": runs,
            "summary": {
                "f1_mean": mean(f1_values),
                "f1_min": min(f1_values) if f1_values else None,
                "f1_max": max(f1_values) if f1_values else None,
                "failed_runs": len(runs) - len(f1_values),
                "spanish_skills": sum(r["spanish_skills"]["count"] for r in runs if "error" not in r),
                "raw_skills": sum(r["spanish_skills"]["total"] for r in runs if "error" not in r),
                "runs_with_spanish": sum(r["spanish_skills"]["count"] > 0 for r in runs if "error" not in r),
            },
        }

results = {
    "metadata": {
        "dataset": args.dataset,
        "prompt_version": prompt_version,
        "model": used_model,
        "runs_per_offer": RUNS_PER_OFFER,
        "timestamp": start_time.isoformat(timespec="seconds"),
    },
    "offers": offers,
    "summary": summarize(offers.values()),
    "summary_by_directory": {
        samples_dir: summarize([o for o in offers.values() if o["samples_dir"] == samples_dir])
        for samples_dir, _ in DATASETS[args.dataset]
    },
}

result_name = f"{prompt_version}_{args.dataset}_{start_time.strftime('%Y-%m-%d_%H-%M')}"
create_json_file(result_name, results)
for samples_dir, directory_summary in results["summary_by_directory"].items():
    f1 = directory_summary["f1_mean"]
    print(f"F1 {samples_dir}: " + ("no successful runs" if f1 is None else f"{f1:.2f}"))
summary = results["summary"]
print(f"Spanish skills before canonicalization: {summary['spanish_skills']}/{summary['raw_skills']} "
      f"(in {summary['runs_with_spanish']} runs)")
print(f"Results saved to results/{result_name}.json")
