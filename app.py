"""MiMo TTS GUI Application."""
import os
import gradio as gr
from dotenv import load_dotenv
from api_client import MiMoTTSClient
from utils.history import HistoryManager
from ui.preset_voice_tab import create_preset_voice_tab
from ui.voice_design_tab import create_voice_design_tab
from ui.voice_clone_tab import create_voice_clone_tab
from ui.styles import CUSTOM_CSS


# Global state
_client = None
_history = HistoryManager()


def get_client(api_key: str) -> MiMoTTSClient:
    """Get or create API client."""
    global _client
    if api_key and (not _client or _client.client.api_key != api_key):
        _client = MiMoTTSClient(api_key)
    return _client


def create_app() -> gr.Blocks:
    """Create the Gradio application."""
    load_dotenv()

    with gr.Blocks(
        title="MiMo TTS 语音合成"
    ) as app:
        gr.Markdown("""
        # MiMo TTS 语音合成工作台
        ### 小米 MiMo-V2.5-TTS 系列语音合成工具
        """)

        with gr.Accordion("API 设置", open=True):
            api_key_input = gr.Textbox(
                label="API Key",
                type="password",
                placeholder="输入您的 MIMO_API_KEY",
                value=os.getenv("MIMO_API_KEY", "")
            )
            api_status = gr.Markdown("请输入 API Key 后开始使用")

        def on_api_key_change(key):
            if not key:
                return "请输入 API Key 后开始使用"
            try:
                get_client(key)
                return "API Key 已设置，可以开始使用"
            except Exception as e:
                return f"错误: {str(e)}"

        api_key_input.change(
            fn=on_api_key_change,
            inputs=[api_key_input],
            outputs=[api_status]
        )

        with gr.Tabs():
            create_preset_voice_tab(get_client, _history, api_key_input)
            create_voice_design_tab(get_client, _history, api_key_input)
            create_voice_clone_tab(get_client, _history, api_key_input)

        gr.Markdown("""
        ---
        **MiMo TTS GUI** - 基于小米 MiMo-V2.5-TTS API

        [API 文档](https://platform.xiaomimimo.com/docs/zh-CN/usage-guide/speech-synthesis-v2.5)
        """)

    return app


def main():
    """Main entry point."""
    app = create_app()
    app.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "127.0.0.1"),
        server_port=int(os.getenv("GRADIO_SERVER_PORT", "7860")),
        share=False,
        show_error=True,
        css=CUSTOM_CSS,
        theme=gr.themes.Soft()
    )


if __name__ == "__main__":
    main()
