"""MiMo TTS GUI Application."""
import os
import gradio as gr
from dotenv import load_dotenv
from api_client import MiMoTTSClient
from utils.history import HistoryManager
from utils.config_manager import ConfigManager
from utils.preset_manager import PresetManager
from ui.preset_voice_tab import create_preset_voice_tab
from ui.voice_design_tab import create_voice_design_tab
from ui.voice_clone_tab import create_voice_clone_tab
from ui.preset_manager_tab import create_preset_manager_tab
from ui.styles import CUSTOM_CSS


# Global state
_client = None
_history = HistoryManager()
_config = ConfigManager()
_preset_manager = PresetManager()


def get_client(api_key: str) -> MiMoTTSClient:
    """Get or create API client."""
    global _client
    if api_key and (not _client or _client.client.api_key != api_key):
        _client = MiMoTTSClient(api_key)
    return _client


def create_app() -> gr.Blocks:
    """Create the Gradio application."""
    load_dotenv()

    # Load saved API key or fall back to env
    saved_key = _config.load_api_key() or os.getenv("MIMO_API_KEY", "")

    with gr.Blocks(
        title="MiMo TTS 语音合成"
    ) as app:
        gr.Markdown("""
        # MiMo TTS 语音合成工作台
        ### 小米 MiMo-V2.5-TTS 系列语音合成工具
        """)

        with gr.Accordion("API 设置", open=not bool(saved_key)):
            with gr.Row():
                api_key_input = gr.Textbox(
                    label="API Key",
                    type="password",
                    placeholder="输入您的 MIMO_API_KEY",
                    value=saved_key,
                    scale=3
                )
                with gr.Column(scale=1):
                    save_key_btn = gr.Button("保存 Key", size="sm")
                    clear_key_btn = gr.Button("清除 Key", size="sm")

            api_status = gr.Markdown(
                "API Key 已加载，可以开始使用" if saved_key else "请输入 API Key 后开始使用"
            )

        def on_api_key_change(key):
            if not key:
                return "请输入 API Key 后开始使用"
            try:
                get_client(key)
                return "API Key 已设置，可以开始使用"
            except Exception as e:
                return f"错误: {str(e)}"

        def on_save_key(key):
            if not key:
                gr.Warning("请先输入 API Key")
                return
            _config.save_api_key(key)
            gr.Info("API Key 已保存")

        def on_clear_key():
            _config.clear_api_key()
            return "", "API Key 已清除"

        api_key_input.change(
            fn=on_api_key_change,
            inputs=[api_key_input],
            outputs=[api_status]
        )

        save_key_btn.click(
            fn=on_save_key,
            inputs=[api_key_input],
            outputs=[]
        )

        clear_key_btn.click(
            fn=on_clear_key,
            outputs=[api_key_input, api_status]
        )

        with gr.Tabs():
            create_preset_voice_tab(get_client, _history, _preset_manager, api_key_input)
            create_voice_design_tab(get_client, _history, _preset_manager, api_key_input)
            create_voice_clone_tab(get_client, _history, _preset_manager, api_key_input)
            create_preset_manager_tab(_preset_manager)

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
