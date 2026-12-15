"""PX4 identity lines must survive the real nested-shell quoting boundary."""
from pathlib import Path
import subprocess

def test_skip_build_does_not_join_target_identity_line():
    script=Path(__file__).resolve().parents[1]/'run_operator_view.sh'
    line=next(line.strip() for line in script.read_text().splitlines() if 'printf' in line and 'Skipping PX4 SITL build;' in line)
    body=('px4_dir=/fixture\n'+line+'\nprintf "%s\\n" '
          '"Target PX4 instance 0: model=x500_2m namespace=/fmu port=8888" '
          '"Camera_Left PX4 instance 1: model=left_stereo_camera namespace=/camera_left/fmu port=8889" '
          '"Camera_Right PX4 instance 2: model=right_stereo_camera namespace=/camera_right/fmu port=8890"')
    result=subprocess.run(['bash','-c',"bash -c '"+body+"'"],check=True,text=True,capture_output=True)
    lines=result.stdout.splitlines()
    assert lines[0]=='Skipping PX4 SITL build; reusing /fixture/build/px4_sitl_default.'
    for label in ('Target','Camera_Left','Camera_Right'):
        assert len([line for line in lines if line.startswith(label+' PX4 instance ')])==1
