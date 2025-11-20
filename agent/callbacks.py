from __future__ import annotations
import json
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any, Optional
from uuid import UUID

if TYPE_CHECKING:
    from langchain_core.agents import AgentAction, AgentFinish

from langchain_core.callbacks import FileCallbackHandler
from langchain_core.outputs import ChatGeneration, LLMResult
from langchain_core.messages import AIMessage

class AgentAnalyticsHandler(FileCallbackHandler):
    def on_llm_start(
        self,
        serialized: dict[str, Any],
        prompts: list[str],
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        tags: Optional[list[str]] = None,
        metadata: Optional[dict[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        """Run when LLM starts running.

        .. warning::
            This method is called for non-chat models (regular LLMs). If you're
            implementing a handler for a chat model, you should use
            ``on_chat_model_start`` instead.

        Args:
            serialized (dict[str, Any]): The serialized LLM.
            prompts (list[str]): The prompts.
            run_id (UUID): The run ID. This is the ID of the current run.
            parent_run_id (UUID): The parent run ID. This is the ID of the parent run.
            tags (Optional[list[str]]): The tags.
            metadata (Optional[dict[str, Any]]): The metadata.
            kwargs (Any): Additional keyword arguments.
        """
        self._write(json.dumps({
            "timestamp": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"),
            "type": "input",
            "id": str(run_id),
            "prompts": prompts
            }, ensure_ascii=False), end="\n")

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        """Collect token usage."""
        # Check for usage_metadata (langchain-core >= 0.2.2)
        try:
            generation = response.generations[0][0]
        except IndexError:
            generation = None

        id = None
        usage_metadata = None
        model_name = None
        message = None
        if isinstance(generation, ChatGeneration):
            try:
                message = generation.message
                id = message.id
                if isinstance(message, AIMessage):
                    usage_metadata = message.usage_metadata
                    model_name = message.response_metadata.get("model_name")
            except AttributeError:
                pass

        try:
            additional_kwargs = message.additional_kwargs
            additional_kwargs.pop("__gemini_function_call_thought_signatures__", None)
            if "function_call" in additional_kwargs:
                if "arguments"in additional_kwargs["function_call"]:
                    additional_kwargs["function_call"]["arguments"] = json.loads(additional_kwargs["function_call"]["arguments"]) 
        except:
            additional_kwargs = {}

        if usage_metadata and model_name and message:
            self._write(json.dumps({
                "timestamp": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"),
                "type": "output",
                "id": id,
                "message": {"content": message.content, "additional_kwargs": message.additional_kwargs},
                "model_name": model_name,
                "usage_metadata": usage_metadata
            }, ensure_ascii=False), end="\n")
    
    def on_chain_start(
        self, serialized: dict[str, Any], inputs: dict[str, Any], **kwargs: Any
    ) -> None:
        """Print that we are entering a chain.

        Args:
            serialized: The serialized chain information.
            inputs: The inputs to the chain.
            **kwargs: Additional keyword arguments that may contain ``'name'``.

        """
        # name = (
        #     kwargs.get("name")
        #     or serialized.get("name", serialized.get("id", ["<unknown>"])[-1])
        #     or "<unknown>"
        # )
        # self._write(f"\n\n> Entering new {name} chain...", end="\n")
        return

    def on_chain_end(self, outputs: dict[str, Any], **kwargs: Any) -> None:
        """Print that we finished a chain.

        Args:
            outputs: The outputs of the chain.
            **kwargs: Additional keyword arguments.

        """
        # self._write("\n> Finished chain.", end="\n")
        return

    def on_agent_action(
        self, action: AgentAction, color: Optional[str] = None, **kwargs: Any
    ) -> Any:
        """Handle agent action by writing the action log.

        Args:
            action: The agent action containing the log to write.
            color: Color override for this specific output. If ``None``, uses
                ``self.color``.
            **kwargs: Additional keyword arguments.

        """
        # self._write(action.log, color=color or self.color)
        return

    def on_tool_end(
        self,
        output: str,
        color: Optional[str] = None,
        observation_prefix: Optional[str] = None,
        llm_prefix: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Handle tool end by writing the output with optional prefixes.

        Args:
            output: The tool output to write.
            color: Color override for this specific output. If ``None``, uses
                ``self.color``.
            observation_prefix: Optional prefix to write before the output.
            llm_prefix: Optional prefix to write after the output.
            **kwargs: Additional keyword arguments.

        """
        # if observation_prefix is not None:
        #     self._write(f"\n{observation_prefix}")
        # self._write(output)
        # if llm_prefix is not None:
        #     self._write(f"\n{llm_prefix}")
        return

    def on_text(
        self, text: str, color: Optional[str] = None, end: str = "", **kwargs: Any
    ) -> None:
        """Handle text output.

        Args:
            text: The text to write.
            color: Color override for this specific output. If ``None``, uses
                ``self.color``.
            end: String appended after the text. Defaults to ``""``.
            **kwargs: Additional keyword arguments.

        """
        # self._write(text, color=color or self.color, end=end)
        return

    def on_agent_finish(
        self, finish: AgentFinish, color: Optional[str] = None, **kwargs: Any
    ) -> None:
        """Handle agent finish by writing the finish log.

        Args:
            finish: The agent finish object containing the log to write.
            color: Color override for this specific output. If ``None``, uses
                ``self.color``.
            **kwargs: Additional keyword arguments.

        """
        # self._write(finish.log, color=color or self.color, end="\n")
        return