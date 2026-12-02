from synonyms import canonicalize

def normalize_text(text):
    return text.lower().strip()

def normalize_skill(name):
    return normalize_text(canonicalize(name))

def compare_skills(predicted, expected):

    predicted_set = set(normalize_skill(x) for x in predicted)
    expected_set = set(normalize_skill(x) for x in expected)

    true_positives = predicted_set.intersection(expected_set)
    false_positives = predicted_set.difference(expected_set)
    false_negatives = expected_set.difference(predicted_set)

    amount_true_positives = len(true_positives)
    amount_false_positives = len(false_positives)
    amount_false_negatives = len(false_negatives)

    default_score = 1 if not predicted_set and not expected_set else 0

    return {
        "true_positives": list(true_positives),
        "false_positives": list(false_positives),
        "false_negatives": list(false_negatives),
        "precision": amount_true_positives / (amount_true_positives + amount_false_positives) if (amount_true_positives + amount_false_positives) > 0 else default_score,
        "recall": amount_true_positives / (amount_true_positives + amount_false_negatives) if (amount_true_positives + amount_false_negatives) > 0 else default_score,
        "f1_score": (2 * amount_true_positives) / (2 * amount_true_positives + amount_false_positives + amount_false_negatives) if (2 * amount_true_positives + amount_false_positives + amount_false_negatives) > 0 else default_score
    }

if __name__ == "__main__":
    expected = ["Python", "AWS"]
    predicted = ["Python", "SQL"]
    result = compare_skills(predicted, expected)

    print(result)