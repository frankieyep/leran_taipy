from taipy.gui import Gui, notify
import json

# 示例图像（放你自己的图片路径）
image_path = "https://sample-files.com/downloads/images/jpg/color_test_800x600_118kb.jpg"

# 存储标注数据
annotations = []
label_input = ''

# 当前框的坐标信息和类别
start_x = start_y = end_x = end_y = 0
current_class = ""
annotations_json = ""
temp_annotation = ""


# 提交标注
def submit_annotation(state):
    box = {
        "class": state.current_class,
        "x1": state.start_x,
        "y1": state.start_y,
        "x2": state.end_x,
        "y2": state.end_y
    }
    annotations.append(box)
    notify(state, "success", f"标注已添加：{box}")
    state.current_class = ""
    state.annotations_json = json.dumps(annotations, indent=2)

# 清空标注
def clear_annotations(state):
    annotations.clear()
    state.annotations_json = ""
    notify(state, "info", "已清空所有标注")

def on_click_image(state, id, payload):
    print(state)
    print(id)
    print(payload)
    print('------------------')

def add_annotation(state):
    print('sss')

page = """
<|part|class_name=container|
### 图像目标检测标注工具
<|{image_path}|image|id=target_image|on_action=on_click_image|>

<|标注标签:|text|>
<|{label_input}|input|id=label_input|>
<|添加标注|button|on_action=add_annotation|>

<|{annotations_json}|raw|>


|>

"""

if __name__ == "__main__":
    
    Gui(page).run(title="图像标注工具", debug=True, use_reloader=True)
