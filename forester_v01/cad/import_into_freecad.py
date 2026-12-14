"""Run with freecadcmd to create a native editable BREP assembly document.
The source parametrization is build_cad.py + design_spec.json; this imported
FreeCAD document does not contain a fully constrained manufacturing feature tree.
"""
import os
from pathlib import Path
import FreeCAD as App
import Import
base=Path(__file__).resolve().parent
doc=App.newDocument('Forester10mV01')
Import.insert(str(base/'forester_10m_v01.step'),doc.Name)
doc.addObject('App::FeaturePython','ConceptNotes')
note=doc.getObject('ConceptNotes')
note.addProperty('App::PropertyString','Status');note.Status='Concept v0.1; assigned mass model; not a manufacturing or certified load-rated design'
note.addProperty('App::PropertyString','ParameterSource');note.ParameterSource='design_spec.json and cad/build_cad.py'
note.addProperty('App::PropertyString','Units');note.Units='mm'
doc.recompute()
doc.saveAs(str(base/'forester_10m_v01.FCStd'))
print('SAVED_NATIVE',len(doc.Objects))
App.closeDocument(doc.Name)
