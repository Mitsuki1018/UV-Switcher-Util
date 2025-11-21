bl_info = {
    "name": "UV Switcher Utility",
    "author": "Murasaki Mitsuki",
    "version": (1, 1),
    "blender": (3, 0, 0),
    "location": "3Dビュー > Nパネル > UV Switcher",
    "description": "選択中オブジェクトのUV1/UV2切替とUV複製ツール",
    "warning": "",
    "category": "UV",
}

import bpy

class UVSwitcherPanel(bpy.types.Panel):
    bl_label = "UV Switcher"
    bl_idname = "VIEW3D_PT_uv_switcher"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'UV Switcher'

    def draw(self, context):
        layout = self.layout
        objs = [o for o in context.selected_objects if o.type == 'MESH']
        total = len(objs)
        if total == 0:
            layout.label(text="メッシュが選択されていません。")
            return

        uv1_count = sum(1 for o in objs if o.data.uv_layers.active_index == 0)
        uv2_count = sum(1 for o in objs if len(o.data.uv_layers) > 1 and o.data.uv_layers.active_index == 1)

        layout.label(text=f"選択中オブジェクト: {total}")
        layout.label(text="アクティブUV:")
        row = layout.row(align=True)

        # 状態を判定
        all_uv1 = uv1_count == total
        all_uv2 = uv2_count == total
        mixed = not (all_uv1 or all_uv2)

        # UV1ボタン
        row.operator("object.activate_uv1", text="UV1", depress=all_uv1 and not mixed)

        # UV2ボタン
        row.operator("object.activate_uv2", text="UV2", depress=all_uv2 and not mixed)

        if mixed:
            layout.label(text="⚠ 混在状態（UV1/UV2が両方存在）", icon='ERROR')

        layout.separator()
        layout.label(text="ユーティリティ:")
        layout.operator("object.copy_uv1_to_uv2", text="UV1 → UV2 複製")


# --- UV切り替え ---
class OBJECT_OT_ActivateUV1(bpy.types.Operator):
    bl_idname = "object.activate_uv1"
    bl_label = "Activate UV1"

    def execute(self, context):
        for obj in bpy.context.selected_objects:
            if obj.type == 'MESH' and obj.data.uv_layers:
                obj.data.uv_layers.active_index = 0
        self.report({'INFO'}, "UV1をアクティブにしました。")
        return {'FINISHED'}


class OBJECT_OT_ActivateUV2(bpy.types.Operator):
    bl_idname = "object.activate_uv2"
    bl_label = "Activate UV2"

    def execute(self, context):
        for obj in bpy.context.selected_objects:
            if obj.type == 'MESH' and len(obj.data.uv_layers) > 1:
                obj.data.uv_layers.active_index = 1
        self.report({'INFO'}, "UV2をアクティブにしました。")
        return {'FINISHED'}


# --- UV1→UV2 コピー ---
class OBJECT_OT_CopyUV1ToUV2(bpy.types.Operator):
    bl_idname = "object.copy_uv1_to_uv2"
    bl_label = "Copy UV1 to UV2"

    def execute(self, context):
        count = 0
        for obj in bpy.context.selected_objects:
            if obj.type != 'MESH':
                continue

            uv_layers = obj.data.uv_layers
            if len(uv_layers) == 0:
                continue

            uv1 = uv_layers[0]
            if len(uv_layers) < 2:
                uv2 = uv_layers.new(name="UVMap.001")
            else:
                uv2 = uv_layers[1]

            for i in range(len(uv1.data)):
                uv2.data[i].uv = uv1.data[i].uv

            count += 1

        self.report({'INFO'}, f"{count} 個のオブジェクトでUV2を生成しました。")
        return {'FINISHED'}


# --- 登録処理 ---
classes = (
    UVSwitcherPanel,
    OBJECT_OT_ActivateUV1,
    OBJECT_OT_ActivateUV2,
    OBJECT_OT_CopyUV1ToUV2,
)

def register():
    for c in classes:
        bpy.utils.register_class(c)

def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)

if __name__ == "__main__":
    register()
