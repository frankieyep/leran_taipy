from taipy import Gui
from taipy.gui.state import State
from taipy.gui.gui_actions import notify
import pandas as pd
import json
import os
from PIL import Image
import base64
from io import BytesIO

# 初始化数据
annotation_data = []
current_index = 0
labels = ["汽车", "行人", "交通灯", "道路标志"]
current_box = None  # 当前正在绘制的框
temp_boxes = []     # 临时框（未确认）
confirmed_boxes = []  # 已确认的框

# 加载待标注图像数据
def load_data(state: State):
    try:
        # 假设CSV文件包含图像路径
        df = pd.read_csv("images_to_annotate.csv")
        state.annotation_data = df.to_dict("records")
        # 初始化标注字段
        for item in state.annotation_data:
            if "annotations" not in item:
                item["annotations"] = []
            if "annotated" not in item:
                item["annotated"] = False
        notify(state, "success", f"成功加载 {len(state.annotation_data)} 张图像")
        # 重置当前标注状态
        state.confirmed_boxes = []
        state.temp_boxes = []
        state.current_box = None
    except Exception as e:
        notify(state, "error", f"加载数据失败: {str(e)}")

# 保存标注结果
def save_annotations(state: State):
    try:
        if state.annotation_data:
            # 保存当前图像的标注
            state.annotation_data[state.current_index]["annotations"] = state.confirmed_boxes
            state.annotation_data[state.current_index]["annotated"] = True

        with open("image_annotations_result.json", "w", encoding="utf-8") as f:
            json.dump(state.annotation_data, f, ensure_ascii=False, indent=2)
        notify(state, "success", "标注结果已保存")
    except Exception as e:
        notify(state, "error", f"保存失败: {str(e)}")

# 图像转Base64用于显示
def image_to_base64(image_path):
    try:
        with Image.open(image_path) as img:
            # 调整图像大小以适应界面
            max_size = (800, 600)
            img.thumbnail(max_size)

            buffered = BytesIO()
            img.save(buffered, format="PNG")
            return "data:image/png;base64," + base64.b64encode(buffered.getvalue()).decode()
    except Exception as e:
        print(f"图像处理错误: {e}")
        return None

# 导航控制
def prev_item(state: State):
    if state.annotation_data:
        # 保存当前图像的标注
        state.annotation_data[state.current_index]["annotations"] = state.confirmed_boxes
        state.current_index = max(state.current_index - 1, 0)
        # 加载新图像的标注
        state.confirmed_boxes = state.annotation_data[state.current_index].get("annotations", [])
        state.temp_boxes = []
        state.current_box = None

def next_item(state: State):
    if state.annotation_data:
        # 保存当前图像的标注
        state.annotation_data[state.current_index]["annotations"] = state.confirmed_boxes
        state.current_index = min(state.current_index + 1, len(state.annotation_data) - 1)
        # 加载新图像的标注
        state.confirmed_boxes = state.annotation_data[state.current_index].get("annotations", [])
        state.temp_boxes = []
        state.current_box = None

# 标注事件处理
def start_drawing(state: State, x, y):
    state.current_box = {
        "x1": x,
        "y1": y,
        "x2": x,
        "y2": y,
        "label": state.selected_label
    }
    state.temp_boxes = [state.current_box]

def update_drawing(state: State, x, y):
    if state.current_box:
        state.current_box["x2"] = x
        state.current_box["y2"] = y
        state.temp_boxes = [state.current_box]

def confirm_drawing(state: State):
    if state.current_box:
        # 确保坐标正确（x1 < x2, y1 < y2）
        box = state.current_box.copy()
        box["x1"], box["x2"] = min(box["x1"], box["x2"]), max(box["x1"], box["x2"])
        box["y1"], box["y2"] = min(box["y1"], box["y2"]), max(box["y1"], box["y2"])

        state.confirmed_boxes.append(box)
        state.temp_boxes = []
        state.current_box = None

def delete_last_box(state: State):
    if state.confirmed_boxes:
        state.confirmed_boxes.pop()

page = """
# 图像标注工具

<|{len(annotation_data)} 张图像 | class="text-info">

<|layout|columns=1 1 1|
<|加载数据|button|on_action=load_data|>
<|保存结果|button|on_action=save_annotations|>
<|删除最后一个框|button|on_action=delete_last_box|>
|>

<|layout|columns=1 1|
<|**当前进度**: {current_index + 1}/{len(annotation_data)}|>

<|上一张|button|on_action=prev_item|disabled={current_index == 0 or not annotation_data}|>
<|下一张|button|on_action=next_item|disabled={current_index == len(annotation_data)-1 or not annotation_data}|>
|>

<|
**标注状态**:
<|{annotation_data[current_index]["annotated"] if annotation_data else False}|checkbox|label=已标注|disabled=True|>
|>
|>

---

**选择标签**:
<|layout|columns=4|
<|{label}|button|on_action=lambda s: setattr(s, 'selected_label', label)|for label in labels|>
|>
<|当前标签: {selected_label}|text|>

**待标注图像**:
<|container|style=position: relative; display: inline-block;|
    <|{image_to_base64(annotation_data[current_index]["path"]) if annotation_data else ""}|image|width=800px|on_mouse_down=start_drawing|on_mouse_move=update_drawing|on_mouse_up=confirm_drawing|>


|>

**已标注结果**:
<|{confirmed_boxes}|table|>
"""


if __name__ == "__main__":
    # 确保示例数据文件存在
    if not os.path.exists("images_to_annotate.csv"):
        # 这里使用示例图像，实际使用时替换为你的图像路径
        pd.DataFrame({
            "id": [1, 2, 3],
            "path": [
                "sample1.jpg",  # 请替换为实际图像路径
                "sample2.jpg",  # 请替换为实际图像路径
                "sample3.jpg"   # 请替换为实际图像路径
            ]
        }).to_csv("images_to_annotate.csv", index=False)

    # 初始化选中的标签
    selected_label = labels[0]

    Gui(page).run(title="图像标注工具", port=5000)
