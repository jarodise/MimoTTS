"""Preset manager tab for managing custom voice presets."""
import os
import gradio as gr
from utils.preset_manager import PresetManager


def create_preset_manager_tab(preset_manager: PresetManager):
    """Create the preset manager tab."""
    with gr.Tab("预设管理"):
        gr.Markdown("## 自定义音色预设管理")

        gr.Markdown("在这里管理你保存的自定义音色预设。")

        preset_list = gr.Markdown("暂无预设")

        refresh_btn = gr.Button("刷新列表")

        with gr.Row():
            selected_id = gr.Textbox(label="预设 ID", placeholder="输入或粘贴预设 ID...")
            load_btn = gr.Button("加载预设", variant="primary")
            delete_btn = gr.Button("删除预设", variant="stop")

        preset_detail = gr.Markdown("")

        def get_presets_markdown():
            """Get presets as markdown list."""
            try:
                presets = preset_manager.list_presets()
                if not presets:
                    return "暂无预设"

                lines = ["| ID | 名称 | 类型 | 创建时间 |", "|---|---|---|---|"]
                for p in presets:
                    ptype = "音色设计" if p["type"] == "voice_design" else "音色复刻"
                    created = p.get("created_at", "")[:16].replace("T", " ")
                    pid = p["id"][:8] + "..."
                    lines.append(f"| {pid} | {p['name']} | {ptype} | {created} |")
                return "\n".join(lines)
            except Exception as e:
                return f"加载失败: {str(e)}"

        def on_refresh():
            return get_presets_markdown()

        refresh_btn.click(fn=on_refresh, outputs=[preset_list])

        def on_load(preset_id):
            if not preset_id or not preset_id.strip():
                gr.Warning("请输入预设 ID")
                return ""
            try:
                preset = preset_manager.get_preset(preset_id.strip())
                if not preset:
                    gr.Warning("预设不存在")
                    return ""

                ptype = "音色设计" if preset["type"] == "voice_design" else "音色复刻"
                detail = f"### {preset['name']}\n\n"
                detail += f"- **类型**: {ptype}\n"
                detail += f"- **创建时间**: {preset.get('created_at', '')[:16].replace('T', ' ')}\n"

                if preset["type"] == "voice_design":
                    detail += f"- **音色描述**: {preset.get('description', '')}\n"
                else:
                    detail += f"- **音频文件**: {preset.get('audio_file', '')}\n"

                return detail
            except Exception as e:
                return f"加载失败: {str(e)}"

        load_btn.click(
            fn=on_load,
            inputs=[selected_id],
            outputs=[preset_detail]
        )

        def on_delete(preset_id):
            if not preset_id or not preset_id.strip():
                gr.Warning("请输入预设 ID")
                return get_presets_markdown()
            try:
                success = preset_manager.delete_preset(preset_id.strip())
                if success:
                    gr.Info("预设已删除")
                else:
                    gr.Warning("预设不存在")
            except Exception as e:
                gr.Error(f"删除失败: {str(e)}")
            return get_presets_markdown()

        delete_btn.click(
            fn=on_delete,
            inputs=[selected_id],
            outputs=[preset_list]
        )

        # Auto-load on tab creation
        app_load = gr.Markdown(get_presets_markdown(), visible=False)
