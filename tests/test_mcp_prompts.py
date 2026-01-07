"""Tests for MCP prompts."""
import pytest

from src.mcp.prompts import PromptManager


class TestPromptManager:
    """Test PromptManager functionality."""

    @pytest.fixture
    def mock_logger(self, mocker):
        """Create a mock logger."""
        return mocker.Mock()

    @pytest.fixture
    def prompt_manager(self, mock_logger):
        """Create a PromptManager instance."""
        return PromptManager(mock_logger)

    def test_list_prompts(self, prompt_manager):
        """Test listing available prompts."""
        result = prompt_manager.list_prompts()

        assert "prompts" in result
        prompts = result["prompts"]
        assert len(prompts) == 3

        # Check prompt names
        prompt_names = [p["name"] for p in prompts]
        assert "create_receipt_assistant" in prompt_names
        assert "search_receipts_assistant" in prompt_names
        assert "receipt_summary_formatter" in prompt_names

        # Check each prompt has required fields
        for prompt in prompts:
            assert "name" in prompt
            assert "description" in prompt
            assert "arguments" in prompt

    def test_get_create_receipt_prompt(self, prompt_manager):
        """Test retrieving create_receipt_assistant prompt."""
        arguments = {"user_request": "Create receipt from John to Jane for $150"}

        result = prompt_manager.get_prompt("create_receipt_assistant", arguments)

        assert result["name"] == "create_receipt_assistant"
        assert "description" in result
        assert "messages" in result
        assert len(result["messages"]) == 2

        # Check system message
        system_msg = result["messages"][0]
        assert system_msg["role"] == "system"
        assert "REQUIRED FIELDS" in system_msg["content"]
        assert "payer_name" in system_msg["content"]
        assert "payee_name" in system_msg["content"]
        assert "amount" in system_msg["content"]
        assert "currency" in system_msg["content"]

        # Check user message
        user_msg = result["messages"][1]
        assert user_msg["role"] == "user"
        assert user_msg["content"] == "Create receipt from John to Jane for $150"

    def test_get_search_receipts_prompt(self, prompt_manager):
        """Test retrieving search_receipts_assistant prompt."""
        arguments = {"user_query": "Show me receipts from last week"}

        result = prompt_manager.get_prompt("search_receipts_assistant", arguments)

        assert result["name"] == "search_receipts_assistant"
        assert "messages" in result
        assert len(result["messages"]) == 2

        # Check system message
        system_msg = result["messages"][0]
        assert system_msg["role"] == "system"
        assert "AVAILABLE FILTERS" in system_msg["content"]
        assert "payer_name" in system_msg["content"]
        assert "payee_name" in system_msg["content"]

        # Check user message
        user_msg = result["messages"][1]
        assert user_msg["role"] == "user"
        assert user_msg["content"] == "Show me receipts from last week"

    def test_get_receipt_summary_prompt_detailed(self, prompt_manager):
        """Test retrieving receipt_summary_formatter prompt with detailed style."""
        receipt_data = '{"serial_number": "2026-000001", "amount": "100.00"}'
        arguments = {"receipt_data": receipt_data, "format_style": "detailed"}

        result = prompt_manager.get_prompt("receipt_summary_formatter", arguments)

        assert result["name"] == "receipt_summary_formatter"
        assert "messages" in result
        assert len(result["messages"]) == 2

        # Check system message includes style
        system_msg = result["messages"][0]
        assert "detailed" in system_msg["content"]
        assert "FORMAT STYLE" in system_msg["content"]

        # Check user message
        user_msg = result["messages"][1]
        assert receipt_data in user_msg["content"]

    def test_get_receipt_summary_prompt_default_style(self, prompt_manager):
        """Test receipt summary prompt with default style."""
        receipt_data = '{"serial_number": "2026-000001"}'
        arguments = {"receipt_data": receipt_data}

        result = prompt_manager.get_prompt("receipt_summary_formatter", arguments)

        # Should use default "detailed" style
        system_msg = result["messages"][0]
        assert "detailed" in system_msg["content"]

    def test_get_prompt_missing_required_argument(self, prompt_manager):
        """Test getting prompt with missing required argument."""
        with pytest.raises(ValueError, match="Missing required arguments"):
            prompt_manager.get_prompt("create_receipt_assistant", {})

    def test_get_prompt_nonexistent_prompt(self, prompt_manager):
        """Test getting a non-existent prompt."""
        with pytest.raises(ValueError, match="Prompt not found"):
            prompt_manager.get_prompt("nonexistent_prompt", {})

    def test_create_prompt_content_quality(self, prompt_manager):
        """Test that create_receipt_assistant has quality guidance."""
        arguments = {"user_request": "Test request"}
        result = prompt_manager.get_prompt("create_receipt_assistant", arguments)

        system_content = result["messages"][0]["content"]

        # Should have clear rules
        assert "RULES:" in system_content
        
        # Should have examples
        assert "EXAMPLES" in system_content

        # Should mention tool calling
        assert "receipt.create" in system_content.lower()

    def test_search_prompt_content_quality(self, prompt_manager):
        """Test that search_receipts_assistant has quality guidance."""
        arguments = {"user_query": "Test query"}
        result = prompt_manager.get_prompt("search_receipts_assistant", arguments)

        system_content = result["messages"][0]["content"]

        # Should have clear rules
        assert "RULES:" in system_content

        # Should have examples
        assert "EXAMPLES" in system_content

        # Should mention tool calling
        assert "receipt.search" in system_content.lower()

    def test_summary_prompt_content_quality(self, prompt_manager):
        """Test that receipt_summary_formatter has quality guidance."""
        arguments = {"receipt_data": "test", "format_style": "brief"}
        result = prompt_manager.get_prompt("receipt_summary_formatter", arguments)

        system_content = result["messages"][0]["content"]

        # Should describe different styles
        assert "detailed" in system_content
        assert "brief" in system_content
        assert "table" in system_content

        # Should have formatting rules
        assert "FORMATTING RULES" in system_content or "RULES" in system_content

        # Should have examples
        assert "EXAMPLES" in system_content

    def test_prompt_arguments_metadata(self, prompt_manager):
        """Test that prompt metadata includes correct argument specifications."""
        result = prompt_manager.list_prompts()
        prompts = result["prompts"]

        # Find create_receipt_assistant
        create_prompt = next(
            p for p in prompts if p["name"] == "create_receipt_assistant"
        )
        args = create_prompt["arguments"]
        assert len(args) == 1
        assert args[0]["name"] == "user_request"
        assert args[0]["required"] is True

        # Find search_receipts_assistant
        search_prompt = next(
            p for p in prompts if p["name"] == "search_receipts_assistant"
        )
        args = search_prompt["arguments"]
        assert len(args) == 1
        assert args[0]["name"] == "user_query"
        assert args[0]["required"] is True

        # Find receipt_summary_formatter
        summary_prompt = next(
            p for p in prompts if p["name"] == "receipt_summary_formatter"
        )
        args = summary_prompt["arguments"]
        assert len(args) == 2
        receipt_data_arg = next(a for a in args if a["name"] == "receipt_data")
        format_style_arg = next(a for a in args if a["name"] == "format_style")
        assert receipt_data_arg["required"] is True
        assert format_style_arg["required"] is False
