"""Run established settings and menu/qualifying suites against VK-Presentation."""
from pathlib import Path
import os
R=Path(__file__).resolve().parents[1]
os.environ['VK_BUILD_PREFIX']='VK-Presentation';os.environ['VK_REPORT_PREFIX']='presentation'
for name in ['verify_settings.py','verify_native_menus.py','verify_session_records.py']:
    path=R/'tools'/name;source=path.read_text()
    if name=='verify_settings.py':
        source=source.replace('VK-Settings-','VK-Presentation-').replace('analysis/settings-verification.json','analysis/presentation-settings-verification.json')
    if name=='verify_native_menus.py':
        # Startup/title transition is covered by verify_presentation.py. These
        # established menu oracles deliberately start at the main menu.
        source=source.replace('call(setup);call(render);','call(setup);put(phase,0);call(render);')
    exec(compile(source,str(path),'exec'),{'__file__':str(path),'__name__':'__main__'})
