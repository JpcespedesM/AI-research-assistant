## required_skills / nice_to_have_skills

**What counts as a skill:** Technical skills or the technical stack required to perform the role, as well as soft skills explicitly required for the position.

**What does NOT count:** Regulations or standards, types of experience such as internships, sub-concepts such as "functions", or certifications of any kind.

**Classification:**
- Requirements / Qualifications section → `required_skills`
- "Nice to have" / "Preferred" / "Plus" section → `nice_to_have`
- Mentioned only in responsibilities → Do not include anything from the responsibilities section.
- Job posting without identifiable sections → Leave both lists empty.

**Normalization:**
- Alternatives ("X or Y") → Include all skills presented as alternatives to one another.
- Variants of the same technology (Spark/PySpark, Delta Lake/Delta Tables) → Keep only the first one mentioned. If two skills are identified as equivalent, keep only the first one encountered.

- Known synonyms → `synonyms.json` maps each variant to a canonical name, which takes precedence over the first mention. It is applied in code to both predicted and expected skills. Do not add equivalences that change meaning (e.g. "Conversational English" → "English", "Teamwork" → "Collaboration", "ETL" → "ETL/ELT").

**If there are none:** `nice_to_have = []` (empty list, not null).

## seniority

Only include seniority if the job level is explicitly stated in the job posting. Never infer it from the minimum years of experience required or the number of responsibilities associated with the role, for example.

## remote

Only mark a position as remote if the job posting explicitly states that it is fully remote.

## enterprise / job_title

If an indirect reference is found, the company name or job title may be identified from it.