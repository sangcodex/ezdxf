# License: MIT
"""Run python reproduce.py to transform the drawing and check its last vertex."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

import ezdxf
from ezdxf.math import Matrix44, Vec3


def make_drawing():
    drawing = ezdxf.new("R2010")
    drawing.blocks.new("TAG").add_circle((0, 0), radius=0.25)
    layout = drawing.modelspace()
    tag = layout.add_blockref("TAG", (1, 3))
    layout.add_leader(
        [(-1, -1), (2, -1), (2, 1)],
        dxfattribs={
            "annotation_type": 2,
            "annotation_handle": tag.dxf.handle,
            "leader_offset_block_ref": (1, -2, 0),
            "has_hookline": 0,
        },
    )
    return drawing


def transform(drawing):
    m = Matrix44.scale(2) @ Matrix44.z_rotate(math.pi / 2) @ Matrix44.translate(8, 2, 0)
    for entity in drawing.modelspace():
        entity.transform(m)


def read_result(filename):
    drawing = ezdxf.readfile(filename)
    leader = drawing.modelspace().query("LEADER").first
    tag = drawing.entitydb[leader.dxf.annotation_handle]
    anchor = tag.ocs().to_wcs(tag.dxf.insert)
    expected = Vec3(leader.vertices[-1])
    actual = anchor + leader.dxf.leader_offset_block_ref
    return anchor, expected, actual


if __name__ == "__main__":
    source = Path(__file__).with_name("input.dxf")
    drawing = ezdxf.readfile(source) if source.exists() else make_drawing()
    transform(drawing)
    with TemporaryDirectory() as tmp:
        output = Path(tmp) / "result.dxf"
        drawing.saveas(output)
        anchor, expected, actual = read_result(output)
        print("End vertex", expected)
        print("Block position plus stored offset", actual)
        assert expected.isclose(actual)
