"""
Tests for engine detection and configuration functions.

Tests cover:
- get_engine_config_status() - checking if engines are configured
- Engine registry and factory functions
- API key validation (placeholder detection)
- Claude CLI engine: safe mode, stdin and error reporting
"""

import json
import subprocess

import pytest
from unittest.mock import patch

from whatthepatch import get_engine_config_status


class TestGetEngineConfigStatus:
    """Tests for get_engine_config_status() function."""

    # Claude API tests
    def test_claude_api_configured_with_real_key(self, mock_config_full):
        """Claude API should be configured when API key is set."""
        is_configured, msg = get_engine_config_status("claude-api", mock_config_full)
        assert is_configured is True
        assert "API key configured" in msg

    def test_claude_api_not_configured_placeholder_key(self, mock_config_minimal):
        """Claude API should not be configured with placeholder key."""
        is_configured, msg = get_engine_config_status("claude-api", mock_config_minimal)
        assert is_configured is False
        assert "not configured" in msg.lower()

    def test_claude_api_not_configured_empty_key(self, mock_config_empty):
        """Claude API should not be configured with empty key."""
        is_configured, msg = get_engine_config_status("claude-api", mock_config_empty)
        assert is_configured is False
        assert "not configured" in msg.lower()

    # OpenAI API tests
    def test_openai_api_configured_with_real_key(self, mock_config_full):
        """OpenAI API should be configured when API key is set."""
        is_configured, msg = get_engine_config_status("openai-api", mock_config_full)
        assert is_configured is True
        assert "API key configured" in msg

    def test_openai_api_not_configured_placeholder_key(self, mock_config_minimal):
        """OpenAI API should not be configured with placeholder key."""
        is_configured, msg = get_engine_config_status("openai-api", mock_config_minimal)
        assert is_configured is False
        assert "not configured" in msg.lower()

    # Gemini API tests
    def test_gemini_api_configured_with_real_key(self, mock_config_full):
        """Gemini API should be configured when API key is set."""
        is_configured, msg = get_engine_config_status("gemini-api", mock_config_full)
        assert is_configured is True
        assert "API key configured" in msg

    def test_gemini_api_not_configured_placeholder_key(self, mock_config_minimal):
        """Gemini API should not be configured with placeholder key."""
        is_configured, msg = get_engine_config_status("gemini-api", mock_config_minimal)
        assert is_configured is False
        assert "not configured" in msg.lower()

    # CLI engine tests (claude-cli)
    def test_claude_cli_configured_when_available(self, mock_config_full):
        """Claude CLI should be configured when claude command is in PATH."""
        with patch("shutil.which") as mock_which:
            mock_which.return_value = "/usr/local/bin/claude"
            is_configured, msg = get_engine_config_status("claude-cli", mock_config_full)
            assert is_configured is True
            assert "CLI available" in msg

    def test_claude_cli_not_configured_when_not_found(self, mock_config_full):
        """Claude CLI should not be configured when claude command is not found."""
        with patch("shutil.which") as mock_which:
            mock_which.return_value = None
            mock_config_full["engines"]["claude-cli"]["path"] = ""
            is_configured, msg = get_engine_config_status("claude-cli", mock_config_full)
            assert is_configured is False
            assert "not found" in msg.lower()

    def test_claude_cli_uses_custom_path(self, mock_config_full):
        """Claude CLI should use custom path if configured."""
        mock_config_full["engines"]["claude-cli"]["path"] = "/custom/path/claude"
        is_configured, msg = get_engine_config_status("claude-cli", mock_config_full)
        assert is_configured is True
        assert "CLI available" in msg

    # CLI engine tests (openai-codex-cli)
    def test_openai_codex_cli_configured_when_available(self, mock_config_full):
        """OpenAI Codex CLI should be configured when codex command is in PATH."""
        with patch("shutil.which") as mock_which:
            mock_which.return_value = "/usr/local/bin/codex"
            is_configured, msg = get_engine_config_status("openai-codex-cli", mock_config_full)
            assert is_configured is True
            assert "CLI available" in msg

    def test_openai_codex_cli_not_configured_when_not_found(self, mock_config_full):
        """OpenAI Codex CLI should not be configured when codex command is not found."""
        with patch("shutil.which") as mock_which:
            mock_which.return_value = None
            mock_config_full["engines"]["openai-codex-cli"]["path"] = ""
            is_configured, msg = get_engine_config_status("openai-codex-cli", mock_config_full)
            assert is_configured is False
            assert "not found" in msg.lower()

    # CLI engine tests (gemini-cli)
    def test_gemini_cli_configured_when_available(self, mock_config_full):
        """Gemini CLI should be configured when gemini command is in PATH."""
        with patch("shutil.which") as mock_which:
            mock_which.return_value = "/usr/local/bin/gemini"
            is_configured, msg = get_engine_config_status("gemini-cli", mock_config_full)
            assert is_configured is True
            assert "CLI available" in msg

    def test_gemini_cli_not_configured_when_not_found(self, mock_config_full):
        """Gemini CLI should not be configured when gemini command is not found."""
        with patch("shutil.which") as mock_which:
            mock_which.return_value = None
            mock_config_full["engines"]["gemini-cli"]["path"] = ""
            is_configured, msg = get_engine_config_status("gemini-cli", mock_config_full)
            assert is_configured is False
            assert "not found" in msg.lower()

    # Unknown engine tests
    def test_unknown_engine_returns_false(self, mock_config_full):
        """Unknown engine should return not configured."""
        is_configured, msg = get_engine_config_status("nonexistent-engine", mock_config_full)
        assert is_configured is False
        assert "unknown" in msg.lower()


class TestApiKeyPlaceholderDetection:
    """Tests for API key placeholder detection."""

    def test_claude_api_detects_placeholder(self):
        """Should detect Claude API placeholder key pattern."""
        config = {
            "engines": {
                "claude-api": {"api_key": "sk-ant-api03-..."}
            }
        }
        is_configured, _ = get_engine_config_status("claude-api", config)
        assert is_configured is False

    def test_openai_api_detects_placeholder(self):
        """Should detect OpenAI API placeholder key pattern."""
        config = {
            "engines": {
                "openai-api": {"api_key": "sk-..."}
            }
        }
        is_configured, _ = get_engine_config_status("openai-api", config)
        assert is_configured is False

    def test_gemini_api_detects_placeholder(self):
        """Should detect Gemini API placeholder key pattern."""
        config = {
            "engines": {
                "gemini-api": {"api_key": "AIza..."}
            }
        }
        is_configured, _ = get_engine_config_status("gemini-api", config)
        assert is_configured is False

    def test_real_keys_pass_validation(self):
        """Real API keys should pass validation."""
        test_cases = [
            ("claude-api", "sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxx"),
            ("openai-api", "sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx"),
            ("gemini-api", "AIzaSyAxxxxxxxxxxxxxxxxxxxxxxxx"),
        ]
        for engine, key in test_cases:
            config = {"engines": {engine: {"api_key": key}}}
            is_configured, _ = get_engine_config_status(engine, config)
            assert is_configured is True, f"Real key should pass for {engine}"


class TestEngineRegistry:
    """Tests for engine registry functions."""

    def test_list_engines_returns_all_engines(self):
        """list_engines() should return all available engine names."""
        from engines import list_engines

        engines = list_engines()
        expected = [
            "claude-api",
            "claude-cli",
            "openai-api",
            "openai-codex-cli",
            "gemini-api",
            "gemini-cli",
        ]
        for engine in expected:
            assert engine in engines, f"Missing engine: {engine}"

    def test_get_engine_returns_valid_instance(self, mock_config_full):
        """get_engine() should return engine instance for valid engines."""
        from engines import get_engine

        engine = get_engine("claude-api", mock_config_full)
        assert engine is not None
        assert hasattr(engine, "name")
        assert hasattr(engine, "generate_review")

    def test_get_engine_raises_for_unknown(self, mock_config_full):
        """get_engine() should raise for unknown engine names."""
        from engines import get_engine, EngineError

        with pytest.raises(EngineError):
            get_engine("nonexistent-engine", mock_config_full)


class TestEngineBaseClass:
    """Tests for BaseEngine abstract class."""

    def test_all_engines_have_required_methods(self, mock_config_full):
        """All engines should implement required BaseEngine methods."""
        from engines import list_engines, get_engine

        required_methods = [
            "name",
            "description",
            "validate_config",
            "test_connection",
            "generate_review",
        ]

        for engine_name in list_engines():
            engine = get_engine(engine_name, mock_config_full)
            for method in required_methods:
                assert hasattr(engine, method), f"{engine_name} missing {method}"

    def test_all_engines_have_default_model(self):
        """All API engines should have DEFAULT_MODEL constant."""
        from engines.claude_api import ClaudeAPIEngine
        from engines.openai_api import OpenAIAPIEngine
        from engines.gemini_api import GeminiAPIEngine

        assert hasattr(ClaudeAPIEngine, "DEFAULT_MODEL")
        assert hasattr(OpenAIAPIEngine, "DEFAULT_MODEL")
        assert hasattr(GeminiAPIEngine, "DEFAULT_MODEL")


class TestClaudeCLIEngine:
    """Tests for how the claude-cli engine runs the Claude Code CLI."""

    PR_DATA = {
        "title": "Fix chunk loading",
        "diff": "diff --git a/app.js b/app.js\n",
        "source_branch": "fix/chunks",
        "target_branch": "main",
        "description": "",
    }
    HELP_WITH_SAFE_MODE = "  --safe-mode   Start with all customizations disabled\n"
    HELP_WITHOUT_SAFE_MODE = "  --settings <file-or-json>   Load additional settings\n"

    @staticmethod
    def _fake_cli(calls, help_text, review_returncode=0, review_stdout="", review_stderr=""):
        """A stand-in for subprocess.run that answers --help and the review run."""
        def run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            if cmd[1:] == ["--help"]:
                return subprocess.CompletedProcess(cmd, 0, stdout=help_text, stderr="")
            return subprocess.CompletedProcess(cmd, review_returncode, stdout=review_stdout, stderr=review_stderr)
        return run

    def _review(self, config, calls, **fake):
        from engines.claude_cli import ClaudeCLIEngine

        with patch("engines.claude_cli.shutil.which", return_value="/usr/local/bin/claude"), \
                patch("engines.claude_cli.subprocess.run", side_effect=self._fake_cli(calls, **fake)):
            return ClaudeCLIEngine(config).generate_review(self.PR_DATA, "JOV-1", "Review {pr_title}")

    @staticmethod
    def _review_call(calls):
        return next((cmd, kwargs) for cmd, kwargs in calls if "-p" in cmd)

    def test_review_runs_in_safe_mode_when_supported(self):
        """The review run should use --safe-mode and no stdin when the CLI has the flag."""
        calls = []
        review = self._review(
            {"path": ""}, calls,
            help_text=self.HELP_WITH_SAFE_MODE,
            review_stdout=json.dumps({"is_error": False, "result": "# Review"}),
        )
        cmd, kwargs = self._review_call(calls)
        assert review == "# Review"
        assert "--safe-mode" in cmd
        assert kwargs["stdin"] is subprocess.DEVNULL

    def test_review_skips_safe_mode_on_older_cli(self):
        """A CLI without --safe-mode should be run as before."""
        calls = []
        self._review(
            {"path": ""}, calls,
            help_text=self.HELP_WITHOUT_SAFE_MODE,
            review_stdout=json.dumps({"is_error": False, "result": "# Review"}),
        )
        cmd, _ = self._review_call(calls)
        assert "--safe-mode" not in cmd

    def test_safe_mode_false_skips_flag_and_probe(self):
        """safe_mode: false should leave the flag out without asking the CLI for its help."""
        calls = []
        self._review(
            {"path": "", "safe_mode": False}, calls,
            help_text=self.HELP_WITH_SAFE_MODE,
            review_stdout=json.dumps({"is_error": False, "result": "# Review"}),
        )
        assert all(cmd[1:] != ["--help"] for cmd, _ in calls)
        cmd, _ = self._review_call(calls)
        assert "--safe-mode" not in cmd

    @pytest.mark.parametrize("error", [FileNotFoundError("claude"), subprocess.TimeoutExpired("claude", 30)])
    def test_help_probe_failure_means_no_safe_mode(self, error):
        """A CLI whose --help can't be read should be treated as not having --safe-mode."""
        from engines.claude_cli import ClaudeCLIEngine

        with patch("engines.claude_cli.subprocess.run", side_effect=error):
            assert ClaudeCLIEngine({"path": ""})._isolation_args("claude") == []

    def test_failure_reports_error_not_leading_warnings(self):
        """A failed run should report the CLI's error, not the warnings printed before it."""
        from engines import EngineError

        warning = "Warning: claude.ai MCP servers blocked by enterprise policy: " + ", ".join(
            f"claude.ai Connector {n}" for n in range(30)
        )
        calls = []
        with pytest.raises(EngineError) as raised:
            self._review(
                {"path": ""}, calls,
                help_text=self.HELP_WITH_SAFE_MODE,
                review_returncode=1,
                review_stderr=f"{warning}\nError: No messages returned from query\n",
            )
        assert "No messages returned from query" in str(raised.value)
        assert "Warning:" not in str(raised.value)
