import re,html,sys
for f in sys.argv[2:]:
    t=open(f,errors='ignore').read();t=re.sub(r'(?s)<(script|style|nav|header|footer)[ >].*?</\1>','',t);t=re.sub(r'<(p|br|h\d|li|div)[^>]*>','\n',t);t=html.unescape(re.sub(r'<[^>]+>',' ',t));L=[re.sub(r'\s+',' ',l).strip() for l in t.split('\n')];L=[l for l in L if len(l)>90];print('=====',f);print('\n'.join(L)[:int(sys.argv[1])])
