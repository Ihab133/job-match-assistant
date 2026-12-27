"""Give a job a match score from 0 to 100."""


def match_score(requirements):
    """Return how many percent of the requirements have proof."""
    with_proof = 0
    for name, proof in requirements:
        if proof:
            with_proof = with_proof + 1
    return round(100 * with_proof / len(requirements))