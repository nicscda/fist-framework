# How to Contribute

[![English](https://img.shields.io/badge/lang-English-red)](/i18n/en_US/CONTRIBUTING.md)
[![繁體中文](https://img.shields.io/badge/lang-繁體中文-blue)](/i18n/zh_TW/CONTRIBUTING.md)

Please read this guide and the [Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct) first.

> [!IMPORTANT]
>
> By submitting a contribution to this project, you certify that:
>
> (a) you are the original author or have obtained the necessary rights to submit it; and
> (b) you agree to license your contribution under the project's [LICENSE](/LICENSE).
>
> For more details, see the [Developer Certificate of Origin (DCO)](https://developercertificate.org).

## Issues

Please choose a suitable topic from the [issue list](https://github.com/nicscda/fist-framework/issues/new/choose).

## Development

You need Git, Python 3.12 or later, and uv. A local site build also needs Ruby. The version is in `.ruby-version`.

If the system has no `python` command, use `python3`. `pyproject.toml` requires uv `==0.12.1`. If the local uv version differs, use `uvx uv@0.12.1`.

Run the command-line tool from source:

```sh
uvx uv@0.12.1 run --frozen python3 -m src.cli --help
```

Do not rely on the `fist` command or a PyPI install. See the [package notes](/i18n/en_US/src/README.md).

### Workflow

1. Create a branch from the latest `main`. The branch name must start with `feature/`, `bugfix/`, `hotfix/`, or `test/`, followed only by lowercase letters, digits, and hyphens.

2. Add data. The default `--output-dir` for the interactive command is `out`. To write into `data/`, pass `--output-dir data`:

   ```sh
   uvx uv@0.12.1 run --frozen python3 -m src.cli add -R data --output-dir data
   ```

   You can also copy a [template](/i18n/en_US/templates/) and edit it by hand.

3. Build locally:

   ```sh
   uvx uv@0.12.1 run --frozen python3 -m src.cli build -R data --clean --output-dir out
   ```

4. To preview the site, assemble `site/`, then build with Ruby or the official `ruby:4.0.5` image. See the [handbook](/i18n/en_US/HANDBOOK.md).

`make start` calls the local `uv`. If local uv is not `0.12.1`, that target fails.

## Submitting changes

Open a [pull request](https://github.com/nicscda/fist-framework/compare) and use the repository pull request template.

The pull request title and commit messages must:

- Use one of these types: `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `refactor`, `revert`, `style`, `test`
- Start the subject with a lowercase English letter
- Keep the subject to about 50 characters
- Not end the subject with a period

The pull request body must contain four sections: Description, Type of change, How Has This Been Tested?, and Checklist. Description and testing notes cannot be empty. Check at least one change type. Check every checklist item.

Merging to `main` requires approval, the required checks `Lint Code` and `Check PR Body`, and the preview deployment `github-preview-pages`. Full rules are in the [handbook](/i18n/en_US/HANDBOOK.md).

Publishing to the public repository is described in the [release process](/i18n/en_US/RELEASE.md). Upgrades from 1.x are described in the [upgrading guide](/i18n/en_US/UPGRADING.md).
