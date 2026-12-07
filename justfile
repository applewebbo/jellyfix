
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
# GitHub Issues & Releases
# ============================================================================

# List all releases
[group: 'github']
release-list:
    gh release list -R applewebbo/jellyfix

# Show release details
[group: 'github']
release-show tag:
    gh release view "{{tag}}" -R applewebbo/jellyfix

# Create a new release (auto-creates tag, pushes it, and generates notes from commits)
[group: 'github']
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

    BODY+="### 📖 Full Changelog\nhttps://github.com/applewebbo/jellyfix/compare/${PREV_TAG}...{{tag}}"

    FLAGS=()
    if [ "{{draft}}" = "true" ]; then FLAGS+=(--draft); fi
    if [ "{{prerelease}}" = "true" ]; then FLAGS+=(--prerelease); fi

    echo "🚀 Creating release on GitHub..."
    printf "%b" "$BODY" | gh release create "{{tag}}" \
        -R applewebbo/jellyfix \
        --title "Release {{tag}}" \
        --notes-file - \
        "${FLAGS[@]}"

# Create a new issue
[group: 'github']
issue-create title body="":
    gh issue create -R applewebbo/jellyfix --title "{{title}}" --body "{{body}}"

# Close an issue
[group: 'github']
issue-close number:
    gh issue close "{{number}}" -R applewebbo/jellyfix

# Delete a release (use with caution!)
[group: 'github']
release-delete tag:
    gh release delete "{{tag}}" -R applewebbo/jellyfix --yes
