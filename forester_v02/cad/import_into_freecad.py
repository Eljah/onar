"""FreeCAD BREP assembly; source parametrisation remains JSON + Python.
This is not a fully constrained manufacturing feature tree.
"""
from pathlib import Path
import FreeCAD as App
import Import
base=Path(__file__).resolve().parent
doc=App.newDocument('Forester10mV02')
Import.insert(str(base/'forester_10m_v02.step'),doc.Name)
note=doc.addObject('App::FeaturePython','ConceptNotes')
note.addProperty('App::PropertyString','Status');note.Status='Concept v0.2; no outriggers; assigned masses; not a manufacturing design or rated capacity'
note.addProperty('App::PropertyString','ParameterSource');note.ParameterSource='design_spec.json + results/cad_poses.json + cad/build_cad.py'
note.addProperty('App::PropertyString','Units');note.Units='mm'
note.addProperty('App::PropertyBool','Outriggers');note.Outriggers=False
doc.recompute();doc.saveAs(str(base/'forester_10m_v02.FCStd'))
print('SAVED_NATIVE',len(doc.Objects));App.closeDocument(doc.Name)
