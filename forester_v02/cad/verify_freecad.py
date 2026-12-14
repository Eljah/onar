from pathlib import Path
import json
import FreeCAD as App
base=Path(__file__).resolve().parent
doc=App.openDocument(str(base/'forester_10m_v02.FCStd'))
shapes=[o.Shape for o in doc.Objects if hasattr(o,'Shape') and not o.Shape.isNull() and len(o.Shape.Solids)==1]
r={'object_count':len(doc.Objects),'leaf_shape_objects':len(shapes),'all_shapes_valid':all(s.isValid() for s in shapes),
   'solid_count':sum(len(s.Solids) for s in shapes),'max_z_mm':max(s.BoundBox.ZMax for s in shapes),'min_z_mm':min(s.BoundBox.ZMin for s in shapes),
   'scope':'Single-solid leaf objects; duplicate compound assembly containers and empty objects excluded.'}
(base/'freecad_validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r));App.closeDocument(doc.Name)
