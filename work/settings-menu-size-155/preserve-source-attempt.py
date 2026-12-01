from pathlib import Path
import shutil,json,sys
Q=Path(__file__).resolve().parent
O=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs').resolve()
attempt=sys.argv[1]if len(sys.argv)>1 else'1';assert attempt.isdigit()
source=O/'Warzone-2100-Android-0.99.155-Settings-Menu-Size-Test-Source.zip';target=Q/('source-attempt-'+attempt+'-failed.zip')
assert source.resolve().parent==O and target.resolve().parent==Q.resolve()and source.is_file()and not target.exists()
shutil.move(str(source),str(target))
(Q/'SOURCE-PACKAGE-REPAIR.json').write_text(json.dumps({'firstAttemptPreservedInWork':True,'firstAttemptNotDelivered':True,'reason':'Retained untracked unit-previews.js required an explicit overlay; all changed asset and Java paths are now explicit.'},indent=2))
print('Preserved the failed new archive in work; prior154 source is unchanged')
