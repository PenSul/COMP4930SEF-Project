## Get started

Install [Git](https://git-scm.com/install/),
[mise](https://mise.jdx.dev/installing-mise.html), and
[GitHub CLI](https://cli.github.com/). Then run:

```sh
git clone https://github.com/PenSul/COMP4930SEF-Project.git Project
cd Project
mise trust
mise install
mise exec -- python -m pip install -r requirements-dev.txt
mise run lab
```

Open `project_report.ipynb`. Mise supplies Python 3.12.15 and a local `.venv`.
The same commands work in Windows PowerShell and Linux shells.

## Development

```sh
mise run test
mise run lint
mise run typecheck
```

The checks run on Windows and Linux in GitHub Actions. Keep simple functions
typed and document non-obvious decisions. Coordinate edits to the report notebook;
use member branches and pull requests for contributions.
