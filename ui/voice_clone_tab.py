"""Voice clone synthesis tab."""
import os
import tempfile
import gradio as gr
from utils.history import HistoryManager
from utils.preset_manager import PresetManager
from utils.validators import validate_text, validate_clone_file
from ui.components import (
    create_style_control_section,
    create_audio_output_section,
    build_style_content,
    update_tag_selection,
    toggle_style_visibility
)


def create_voice_clone_tab(get_client, history: HistoryManager, preset_manager: PresetManager, api_key_input):
    """Create the voice clone synthesis tab."""
    with gr.Tab("音色复刻"):
        gr.Markdown("## 使用音频样本复刻音色进行语音合成")

        gr.Markdown("""
        **说明**: 上传一段音频样本（MP3/WAV，最大10MB），系统将复刻该音色进行语音合成。
        """)

        audio_upload = gr.Audio(
            label="上传音频样本",
            type="filepath",
            sources=["upload"]
        )

        upload_status = gr.Markdown("")

        text_input = gr.Textbox(
            label="合成文本",
            placeholder="请输入要合成的文本...",
            lines=5
        )

        gr.Examples(
            examples=[
                "你好，欢迎来到我的世界。",
                "今天天气真好，让我们出去走走吧。",
                "春眠不觉晓，处处闻啼鸟。"
            ],
            inputs=text_input,
            label="示例文本"
        )

        # Style control
        style_controls = create_style_control_section()

        with gr.Row():
            synthesize_btn = gr.Button("开始合成", variant="primary", scale=3)
            clear_btn = gr.Button("清空", scale=1)

        audio_output, status_text = create_audio_output_section()

        with gr.Row():
            save_history_btn = gr.Button("保存到历史")
            save_preset_btn = gr.Button("保存为音色预设", variant="secondary")

        with gr.Group(visible=False) as save_preset_group:
            preset_name_input = gr.Textbox(label="预设名称", placeholder="输入预设名称...")
            with gr.Row():
                confirm_save_btn = gr.Button("确认保存", variant="primary", size="sm")
                cancel_save_btn = gr.Button("取消", size="sm")

        # Event handlers
        style_controls["style_mode"].change(
            fn=toggle_style_visibility,
            inputs=[style_controls["style_mode"]],
            outputs=[
                style_controls["natural_group"],
                style_controls["tag_group"],
                style_controls["director_group"]
            ]
        )

        style_controls["tag_category"].change(
            fn=update_tag_selection,
            inputs=[style_controls["tag_category"]],
            outputs=[style_controls["tag_selection"]]
        )

        def on_upload(audio_path):
            if audio_path is None:
                return ""
            is_valid, error = validate_clone_file(audio_path)
            if not is_valid:
                gr.Warning(error)
                return f"**错误**: {error}"
            filename = os.path.basename(audio_path)
            size_mb = os.path.getsize(audio_path) / (1024 * 1024)
            return f"**已上传**: {filename} ({size_mb:.1f}MB)"

        audio_upload.change(
            fn=on_upload,
            inputs=[audio_upload],
            outputs=[upload_status]
        )

        def on_synthesize(api_key, audio_path, text, style_mode, natural_instruction,
                          tag_category, tag_selection, custom_tag,
                          role_desc, scene_desc, direction_desc):
            if not api_key:
                gr.Warning("请先设置 API Key")
                return None, "**错误**: 请先设置 API Key"

            is_valid, error = validate_text(text)
            if not is_valid:
                gr.Warning(error)
                return None, f"**错误**: {error}"

            if audio_path is None:
                gr.Warning("请上传音频样本")
                return None, "**错误**: 请上传音频样本"

            is_valid, error = validate_clone_file(audio_path)
            if not is_valid:
                gr.Warning(error)
                return None, f"**错误**: {error}"

            # Build style content
            style_instruction, audio_tag = build_style_content(
                style_mode, natural_instruction, tag_category, tag_selection,
                custom_tag, role_desc, scene_desc, direction_desc
            )

            try:
                client = get_client(api_key)
                audio_bytes = client.synthesize_with_clone(
                    text=text,
                    audio_sample_path=audio_path,
                    style_instruction=style_instruction,
                    audio_tag=audio_tag
                )

                os.makedirs("tmp", exist_ok=True)
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False, dir="tmp") as f:
                    f.write(audio_bytes)
                    output_path = f.name

                return output_path, "**成功**: 合成完成"

            except ValueError as e:
                gr.Error(str(e))
                return None, f"**错误**: {str(e)}"

        synthesize_btn.click(
            fn=on_synthesize,
            inputs=[
                api_key_input, audio_upload, text_input,
                style_controls["style_mode"],
                style_controls["natural_instruction"],
                style_controls["tag_category"],
                style_controls["tag_selection"],
                style_controls["custom_tag"],
                style_controls["role_desc"],
                style_controls["scene_desc"],
                style_controls["direction_desc"]
            ],
            outputs=[audio_output, status_text]
        )

        def on_save_history(text, audio_path, audio_output):
            if audio_output is None:
                gr.Warning("请先合成音频")
                return
            sample_name = os.path.basename(audio_path) if audio_path else "unknown"
            history.save_voice_clone(text, sample_name, "", audio_output)
            gr.Info("已保存到历史记录")

        save_history_btn.click(
            fn=on_save_history,
            inputs=[text_input, audio_upload, audio_output],
            outputs=[]
        )

        def on_show_save_preset(audio_path):
            if audio_path is None:
                gr.Warning("请先上传音频样本")
                return gr.update(visible=False)
            return gr.update(visible=True)

        save_preset_btn.click(
            fn=on_show_save_preset,
            inputs=[audio_upload],
            outputs=[save_preset_group]
        )

        def on_confirm_save_preset(name, audio_path):
            if not name or not name.strip():
                gr.Warning("请输入预设名称")
                return gr.update(visible=False)
            preset_manager.save_voice_clone(name.strip(), audio_path)
            gr.Info(f"预设 '{name}' 已保存")
            return gr.update(visible=False)

        confirm_save_btn.click(
            fn=on_confirm_save_preset,
            inputs=[preset_name_input, audio_upload],
            outputs=[save_preset_group]
        )

        cancel_save_btn.click(
            fn=lambda: gr.update(visible=False),
            outputs=[save_preset_group]
        )

        def on_clear():
            return None, "", None, "", None, ""

        clear_btn.click(
            fn=on_clear,
            outputs=[audio_upload, text_input, audio_output, status_text, upload_status]
        )
