# Nikita Akimov
# interplanety@interplanety.org
#
# GitHub
#    https://github.com/Korchy/1d_shape_loop

import bmesh
import bpy
from bpy.props import EnumProperty
from bpy.types import Operator, Panel, WindowManager
from bpy.utils import register_class, unregister_class

bl_info = {
    "name": "1D Shape Loop",
    "description": "Offset loop on Y axis by offset on X axis",
    "author": "Nikita Akimov, Paul Kotelevets",
    "version": (1, 0, 1),
    "blender": (2, 79, 0),
    "location": "View3D > Tool panel > 1D > Shape Loop",
    "doc_url": "https://github.com/Korchy/1d_shape_loop",
    "tracker_url": "https://github.com/Korchy/1d_shape_loop",
    "category": "All"
}


# MAIN CLASS

class ShapeLoop:

    @classmethod
    def shape_loop(cls, context, direction='-'):
        # shape loop
        # current mode
        mode = context.active_object.mode
        if context.active_object.mode == 'EDIT':
            bpy.ops.object.mode_set(mode='OBJECT')
        # use bmesh
        bm = bmesh.new()
        bm.from_mesh(context.active_object.data)
        bm.verts.ensure_lookup_table()
        # active vertex
        actve_vertex = cls._active_vertex(bm=bm)
        selected_vertices = [_v for _v in bm.verts if _v.select]
        # for each selected vertex offset it by Y to its difference by X with active vertex
        for vertex in selected_vertices:
            diff = actve_vertex.co.x - vertex.co.x
            if direction == '+':
                vertex.co.y += diff
            else:
                vertex.co.y -= diff
        # save changed data to mesh
        bm.to_mesh(context.active_object.data)
        bm.free()
        # return mode back
        bpy.ops.object.mode_set(mode=mode)

    @staticmethod
    def _active_vertex(bm):
        active_vertex = None
        if bm.select_history:
            active_vertex = next((_vertex for _vertex in reversed(bm.select_history) \
                                  if isinstance(_vertex, bmesh.types.BMVert)), None)
        return active_vertex

    @classmethod
    def ui(cls, layout, context):
        # ui panels
        op = layout.operator(
            operator='shape_loop.shape_loop',
            icon='LOOPSEL'
        )
        op.direction = context.window_manager.shape_loop_1d_prop_direction
        row = layout.row()
        row.prop(
            data=context.window_manager,
            property='shape_loop_1d_prop_direction',
            expand=True
        )


# OPERATORS

class ShapeLoop_OT_shape_loop(Operator):
    bl_idname = 'shape_loop.shape_loop'
    bl_label = 'Shape Loop'
    bl_options = {'REGISTER', 'UNDO'}

    direction = EnumProperty(
        name='Direction',
        items=[
            ('+', '+', '+', '', 0),
            ('-', '-', '-', '', 1),
        ],
        default='-'
    )

    def execute(self, context):
        ShapeLoop.shape_loop(
            context=context,
            direction=self.direction
        )
        return {'FINISHED'}


# PANELS

class ShapeLoop_PT_panel(Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'TOOLS'
    bl_label = 'Shape Loop'
    bl_category = '1D'

    def draw(self, context):
        ShapeLoop.ui(
            layout=self.layout,
            context=context
        )


# REGISTER

def register(ui=True):
    WindowManager.shape_loop_1d_prop_direction = EnumProperty(
        name='Direction',
        items=[
            ('+', '+', '+', '', 0),
            ('-', '-', '-', '', 1),
        ],
        default='-'
    )
    register_class(ShapeLoop_OT_shape_loop)
    if ui:
        register_class(ShapeLoop_PT_panel)


def unregister(ui=True):
    if ui:
        unregister_class(ShapeLoop_PT_panel)
    unregister_class(ShapeLoop_OT_shape_loop)
    del WindowManager.shape_loop_1d_prop_direction


if __name__ == "__main__":
    register()
