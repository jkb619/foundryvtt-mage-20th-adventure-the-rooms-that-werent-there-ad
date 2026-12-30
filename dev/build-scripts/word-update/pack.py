import zipfile,os,sys
out=sys.argv[1]
if os.path.exists(out): os.remove(out)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
z.write('work/[Content_Types].xml','[Content_Types].xml')
for r,ds,fs in os.walk('work'):
    for f in fs:
        p=os.path.join(r,f); a=os.path.relpath(p,'work').replace(os.sep,'/')
        if a!='[Content_Types].xml': z.write(p,a)
z.close()
