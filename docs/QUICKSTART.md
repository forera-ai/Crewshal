# Start using Crewshal

Use Python 3.12 or later. These steps install from the checkout into a new virtual environment.

```sh
python3.12 -m venv .venv-crewshal
.venv-crewshal/bin/python -m pip install .
.venv-crewshal/bin/crewshal --help
```

## Discover a repository

Run these commands from the Crewshal checkout. Set `REPOSITORY` to an absolute path.

```sh
.venv-crewshal/bin/crewshal init "$REPOSITORY" --interactive
.venv-crewshal/bin/crewshal show "$REPOSITORY"
```

Crewshal proposes facts and saves them in local state. Discovery does not execute repository commands.

## Prepare a review

Set `BASE` and `HEAD_COMMIT` to the full commit IDs. Set `REVIEW_OUTPUT` to a new path outside the target repository.

```sh
.venv-crewshal/bin/crewshal review "$REPOSITORY" \
  --base "$BASE" --head "$HEAD_COMMIT" \
  --dirty-policy exclude --scope-changed \
  --output "$REVIEW_OUTPUT" --prepare-only
```

Preparation records the committed comparison and excludes local changes. See the [bounded native review guide](R2-MANUAL-TEST-NEXT-SESSION-2026-12-03.md) for authentication and execution requirements.

The [current R3 record](R3-USABLE-BOUNDARY-2026-12-08.md) describes the native bug-fix workflow and its remaining acceptance work.
