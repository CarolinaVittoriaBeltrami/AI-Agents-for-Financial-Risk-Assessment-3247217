"""Install the reviewed final reports; never overwrite existing project files."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath

DELIVERY_SHA256 = 'c48485fcab91f4779edd4e5978abb86ca7868f6c3e8d59cc263a311d509e314d'
CODE_SHA256 = 'dd4c73c35196ce00e6f9a699b0790a445a846c488c629c73aef5c746b587d718'
PREDICTION_SHA256 = '31549cb3db4419db945bbfc89433fd91121265a37d30c0b44d4b97e5d597c6a5'


def sha256(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):digest.update(chunk)
    return digest.hexdigest()


def require(condition,message):
    if not condition:raise ValueError(message)


def install(package,workspace,researcher,actor,expected_code=CODE_SHA256,expected_prediction=PREDICTION_SHA256):
    package,workspace,researcher=map(Path,(package,workspace,researcher))
    manifest_path=package/'delivery_manifest.json'
    require(sha256(manifest_path)==DELIVERY_SHA256,'Package manifest changed')
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    code_path=researcher/'workflow_code_model_freeze.json'
    pred_path=researcher/'workflow_prediction_freeze_recovered.json'
    require(sha256(code_path)==expected_code,'Code/model record changed')
    require(sha256(pred_path)==expected_prediction,'Prediction record changed')
    code=json.loads(code_path.read_text(encoding='utf-8-sig'))
    predictions=json.loads(pred_path.read_text(encoding='utf-8-sig'))
    require(code['workspace'].casefold()==str(workspace).casefold(),'Wrong destination workspace')
    require(actor.casefold()==code['recorded_by'].casefold(),'Run as the researcher account')
    watch={code_path:expected_code,pred_path:expected_prediction}
    for row in code['artifacts']:watch[workspace/row['path']]=row['sha256']
    for row in predictions['predictions']:watch[workspace/row['path']]=row['sha256']
    def check_frozen():
        for path,expected in watch.items():require(sha256(path)==expected,f'Frozen file changed: {path}')
    check_frozen()
    log=workspace/'results/workflow/decisions.md'
    require(log.is_file(),'Existing decision log missing')
    planned=[]
    for row in manifest['install_files']:
        relative=PurePosixPath(row['path'])
        require(not relative.is_absolute() and '..' not in relative.parts and
                relative.parts[:2]==('results','workflow'),'Invalid destination path')
        source=package/str(relative);destination=workspace/str(relative)
        require(destination not in watch and destination!=log and
                destination.name!='run_manifest.md','Refusing to alter a protected file')
        require(sha256(source)==row['sha256'],'Package file changed: '+str(relative))
        require(not destination.exists(),'Destination already exists; no overwrite: '+str(destination))
        planned.append((source,destination,row['sha256']))
    require(len({str(p[1]) for p in planned})==len(planned),'Duplicate destination')
    for source,destination,expected in planned:
        destination.parent.mkdir(parents=True,exist_ok=True)
        with source.open('rb') as source_file,destination.open('xb') as target_file:
            shutil.copyfileobj(source_file,target_file)
        require(sha256(destination)==expected,'Copied file verification failed: '+str(destination))
    check_frozen()
    recorded=datetime.now().astimezone().isoformat(timespec='seconds')
    addition=(f'\n\n## Final reports installed — {recorded}\nRecorded by: {actor}\n'
              f'Delivery manifest SHA-256: {DELIVERY_SHA256}\n'
              f'New files copied exclusively: {len(planned)}\n'
              'Report: results/workflow/report.md\n'
              'Data report: results/workflow/data_integrity_report.md\n'
              'Numerical verification: PASS — results/workflow/final_verification.json\n'
              'Primary H1: partial evidence; ordered comparisons PASS / PASS / FAIL.\n'
              'Existing frozen artifacts unchanged before and after installation.\n'
              'Human manifest/transcript fields remain to be finalized; no complete transcript export is certified here.\n')
    with log.open('r+',encoding='utf-8',newline='\n') as f:
        f.seek(0,os.SEEK_END);f.write(addition)
    print(f'REPORTS_INSTALLED: {len(planned)} new files in {workspace / "results/workflow"}')
    print('Frozen code, models, configuration and predictions unchanged. Manifest not edited.')
    return len(planned)


if __name__=='__main__':
    try:
        require(os.name=='nt','Run this installer on the researcher Windows computer')
        actor=subprocess.check_output(['whoami'],text=True).strip()
        install(Path(__file__).resolve().parent,Path(r'C:\Users\carol\vix-workflow'),
                Path(r'C:\Users\carol\my-analysis'),actor)
    except Exception as error:
        print(f'INSTALL_STOPPED: {type(error).__name__}: {error}',file=sys.stderr)
        print('Preserve files and report the error. Do not delete or retry automatically.',file=sys.stderr)
        sys.exit(1)
