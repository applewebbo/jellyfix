
# Define the default recipe
default:
    @just --list

# ============================================================================
# Development
# ============================================================================

# Run tests
[group: 'dev']
ftest:
    uv run pytest -v

# Run linter and pre-commit hooks
[group: 'dev']
lint:
    uv run ruff check --fix --unsafe-fixes .
    uv run ruff format .
    just _pre-commit run --all-files
    @echo "\n✓ Lint completato"
    @echo "⚠️  Se ci sono file modificati, devono essere ri-staged:"
    @git status --short 2>/dev/null | head -10 || true

# Lint and auto-stage all changes (use before commit)
[group: 'dev']
lint-stage:
    just lint
    @echo "\n📦 Auto-staging delle modifiche..."
    git add -A
    @echo "\n🔍 Eseguo pre-commit sui file staged..."
    just _pre-commit run || true
    @echo "\n📦 Re-staging dopo pre-commit fixes..."
    git add -A
    @echo "✓ File staged. Pronto per il commit"
    @git status --short

_pre-commit *args:
    uvx prek {{ args }}

# ============================================================================
# Codeberg Releases
# ============================================================================

# List all releases
[group: 'codeberg']
release-list:
    #!/usr/bin/env bash
    set -euo pipefail
    TOKEN=$(grep "^CODEBERG_API_TOKEN=" .env | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    echo -e "TAG\tNAME\tPUBLISHED\tDRAFT"
    curl -s "https://codeberg.org/api/v1/repos/webbografico/jellyfix/releases" \
      -H "Authorization: token ${TOKEN}" | \
      jq -r '.[] | "\(.tag_name)\t\(.name)\t\(.published_at)\t\(.draft)"' | \
      column -t -s $'\t'

# Show release details
[group: 'codeberg']
release-show tag:
    #!/usr/bin/env bash
    set -euo pipefail
    TOKEN=$(grep "^CODEBERG_API_TOKEN=" .env | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    curl -s "https://codeberg.org/api/v1/repos/webbografico/jellyfix/releases/tags/{{tag}}" \
      -H "Authorization: token ${TOKEN}" | \
      jq -r '"\nTag: \(.tag_name)\nName: \(.name)\nPublished: \(.published_at)\nDraft: \(.draft)\nPrerelease: \(.prerelease)\n\nURL: \(.html_url)\n\nBody:\n\(.body)\n"'

# Create a new release (auto-creates tag, pushes it, and generates notes from commits)
[group: 'codeberg']
release-create tag previous_tag="" draft="false" prerelease="false":
    #!/usr/bin/env bash
    set -euo pipefail

    # Check if tag already exists locally
    if git rev-parse "{{tag}}" >/dev/null 2>&1; then
        echo "✓ Tag {{tag}} already exists locally"
    else
        echo "📝 Creating tag {{tag}} on current commit..."
        git tag "{{tag}}"
        echo "✓ Tag {{tag}} created"
    fi

    # Push tag to origin
    echo "📤 Pushing tag {{tag}} to origin..."
    if git push origin "{{tag}}" 2>&1 | grep -q "already exists"; then
        echo "✓ Tag {{tag}} already exists on remote"
    else
        echo "✓ Tag {{tag}} pushed to origin"
    fi

    # Get token
    TOKEN=$(grep "^CODEBERG_API_TOKEN=" .env | cut -d'=' -f2 | tr -d '"' | tr -d "'")

    # Determine previous tag if not provided
    if [ "{{previous_tag}}" = "" ]; then
        PREV_TAG=$(git tag --sort=-version:refname | grep -v "{{tag}}" | head -1)
    else
        PREV_TAG="{{previous_tag}}"
    fi

    echo "🔍 Generating release notes (comparing with ${PREV_TAG})..."

    # Generate release notes from commits
    COMMITS=$(git log ${PREV_TAG}..{{tag}} --pretty=format:"- %s" --reverse 2>/dev/null || echo "- Initial release")

    # Parse commits into categories
    FEATURES=$(echo "$COMMITS" | grep -E "^- (✨|feat)" || true)
    FIXES=$(echo "$COMMITS" | grep -E "^- (🐛|fix)" || true)
    CHORES=$(echo "$COMMITS" | grep -E "^- (🔧|chore|📦|build|🎨)" || true)
    TESTS=$(echo "$COMMITS" | grep -E "^- (🧪|test|✅)" || true)
    DOCS=$(echo "$COMMITS" | grep -E "^- (📚|docs)" || true)

    # Build release body
    BODY="## What's New in {{tag}}\n\n"

    if [ -n "$FEATURES" ]; then
        BODY+="### 🚀 Features\n$FEATURES\n\n"
    fi

    if [ -n "$FIXES" ]; then
        BODY+="### 🐛 Bug Fixes\n$FIXES\n\n"
    fi

    if [ -n "$CHORES" ]; then
        BODY+="### 🛠️ Maintenance\n$CHORES\n\n"
    fi

    if [ -n "$TESTS" ]; then
        BODY+="### 🧪 Testing\n$TESTS\n\n"
    fi

    if [ -n "$DOCS" ]; then
        BODY+="### 📖 Documentation\n$DOCS\n\n"
    fi

    BODY+="### 📖 Full Changelog\nhttps://codeberg.org/webbografico/jellyfix/compare/${PREV_TAG}...{{tag}}"

    # Create release via API
    echo "🚀 Creating release on Codeberg..."
    curl -X POST "https://codeberg.org/api/v1/repos/webbografico/jellyfix/releases" \
      -H "Authorization: token ${TOKEN}" \
      -H "Content-Type: application/json" \
      -d "{
        \"tag_name\": \"{{tag}}\",
        \"name\": \"Release {{tag}}\",
        \"body\": \"${BODY}\",
        \"draft\": {{draft}},
        \"prerelease\": {{prerelease}}
      }" | jq -r '"\n✓ Release created successfully!\nURL: \(.html_url)\n"'

# Create a new issue
[group: 'codeberg']
issue-create title body="":
    #!/usr/bin/env bash
    set -euo pipefail
    TOKEN=$(grep "^CODEBERG_API_TOKEN=" .env | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    curl -s -X POST "https://codeberg.org/api/v1/repos/webbografico/jellyfix/issues" \
      -H "Authorization: token ${TOKEN}" \
      -H "Content-Type: application/json" \
      -d "{\"title\": \"{{title}}\", \"body\": \"{{body}}\"}" | \
      jq -r '"✓ Issue created: #\(.number) - \(.title)\nURL: \(.html_url)"'

# Close an issue
[group: 'codeberg']
issue-close number:
    #!/usr/bin/env bash
    set -euo pipefail
    TOKEN=$(grep "^CODEBERG_API_TOKEN=" .env | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    curl -s -X PATCH "https://codeberg.org/api/v1/repos/webbografico/jellyfix/issues/{{number}}" \
      -H "Authorization: token ${TOKEN}" \
      -H "Content-Type: application/json" \
      -d '{"state": "closed"}' | \
      jq -r '"✓ Issue #\(.number) closed"'

# Delete a release (use with caution!)
[group: 'codeberg']
release-delete tag:
    #!/usr/bin/env bash
    set -euo pipefail
    TOKEN=$(grep "^CODEBERG_API_TOKEN=" .env | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    echo "⚠️  Deleting release {{tag}}..."
    curl -X DELETE "https://codeberg.org/api/v1/repos/webbografico/jellyfix/releases/tags/{{tag}}" \
      -H "Authorization: token ${TOKEN}"
    echo "✓ Release {{tag}} deleted"
