# Primary file eligibility

Apply this table in every systematic enumeration (Inventory, both full scan modes, every order and fallback). Match case-insensitively against the normalized, slash-separated TARGET-relative path. Rows are tab-separated regular expressions except prune, a pipe-separated list of literal directory names omitted before enumeration. Hard exclusions win, then the first numeric category wins. No numeric match means excluded. Ordinary documentation, media and unrecognized data have no category. Preserve ambiguous production/test classification for eligible types.

```tsv
prune	.git|.hg|.svn|bin|obj|node_modules|vendor|dist|build|coverage|.next|.nuxt|.venv|venv|target|__pycache__|.terraform|.gradle|.idea|.vs
exclude	(^|/)(docs?|documentation)/.*[.](html?|pdf|rst|adoc|txt|md)$
exclude	(^|/)([.][^/]+/skills|[.]github/(instructions|agents|prompts))/
exclude	[.](g([.]i)?[.]cs|designer[.]cs|generated[.](cs|ts|go)|pb[.]go|min[.](js|css)|map|snap)$
testdir	(^|/)(tests?|__tests__|spec|[^/]+[.](tests|unittests|integrationtests))(/|$)
testfile	(^|/)(test_[^/]+[.]py|[^/]+(_test[.](go|py|rb)|_spec[.]rb|[.](test|spec)[.][cm]?[jt]sx?)|[^/]+[.](tests|unittests|integrationtests)[.](csproj|fsproj|vbproj))$
project	[.](csproj|fsproj|vbproj)$
70	(^|/)(package([.-]lock)?[.]json|yarn[.]lock|pnpm-lock[.]yaml|pom[.]xml|requirements([.-][^/]+)?[.]txt|pyproject[.]toml|poetry[.]lock|pipfile([.]lock)?|go[.](mod|sum)|cargo[.](toml|lock)|composer[.](json|lock)|gemfile([.]lock)?|packages[.]lock[.]json|global[.]json|directory[.](build|packages)[.](props|targets)|nuget[.]config|build[.]gradle([.]kts)?|settings[.]gradle([.]kts)?)$
70	[.](csproj|fsproj|vbproj|sln|slnx|gradle|gemspec)$
80	(^|/)(dockerfile([.][^/]+)?|[^/]+[.]dockerfile|containerfile([.][^/]+)?|jenkinsfile|makefile|vagrantfile|[.]gitlab-ci[.]yml|azure-pipelines[.]ya?ml|(docker-)?compose([.][^/]+)?[.]ya?ml|chart[.]yaml|kustomization[.]ya?ml)$
80	(^|/)([.]github/(workflows|actions)|[.]circleci|k8s|kubernetes|helm|charts|infra)/.*[.]ya?ml$
80	[.](tf|tfvars|bicep|bicepparam)$
80	(^|/)(appsettings([.][^/]+)?[.]json|[.]env([.][^/]+)?|web[.]config|app[.]config|application([.-][^/]+)?[.](properties|ya?ml)|nginx[.]conf|[.]htaccess|[.]npmrc|manifest[.]json|androidmanifest[.]xml|info[.]plist)$
90	[.](sql|sh|bash|zsh|fish|ps1|psm1|psd1|bat|cmd)$
100	[.](cs|fs|fsx|vb|java|kt|kts|scala|groovy|py|pyw|js|jsx|mjs|cjs|ts|tsx|mts|cts|go|rs|c|h|cc|cpp|cxx|hh|hpp|m|mm|swift|php|rb|pl|pm|lua|dart|ex|exs|erl|hrl|clj|cljs|r|sol)$
100	[.](razor|cshtml|vbhtml|html?|vue|svelte|astro|jsp|jspx|aspx|erb|twig|jinja2?|hbs|mustache)$
```

Project metadata: for eligible, regular, in-scope .NET manifests only, an unconditional literal IsTestProject=true or PackageReference Include="Microsoft.NET.Test.Sdk" identifies a test project. Ignore comments. With contradictory markers, conditional-only evidence, malformed metadata, colocated production manifests or unavailable metadata, keep uncertain paths eligible. Use the nearest known owning project directory. A test directory or filename convention is independent evidence. A binary NUL in the initial 8 KiB excludes a file even if its name matches. For BOM-marked UTF-16 text, apply this check to decoded characters so Windows scripts and project files remain eligible. Read no unselected sibling or ancestor manifest.

INCLUDE_TESTS is a public boolean. When omitted, default to excluding tests, except under each explicitly selected test project/directory or at an explicitly selected test file. Do not treat all descendants of an explicitly selected mixed production root as explicitly selected tests. Test inclusion never overrides hard exclusions, ignore rules, file type or SCOPE. Record distinct excluded test manifests as projects when identifiable.

Only matched primary files enter systematic review. An excluded file may supply bounded CONTEXT for a concrete data-flow, configuration or control question under the same SCOPE/path/ignore and read gates. No context or mechanical metadata access earns coverage, a finding, or a history receipt.
