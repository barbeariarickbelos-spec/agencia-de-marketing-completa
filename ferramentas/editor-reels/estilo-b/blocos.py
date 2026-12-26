# Estilo B (caixa vermelha): monta os blocos de legenda (2 a 6 palavras) a partir dos tempos por palavra da v5.
import json, unicodedata, re
L=json.load(open('../v4/legenda4.json'))
st=[]
for c in L['chunks']:
    for w,t in c['w']: st.append([w,t])
EMW={5.3:['CONTA','VAZIA.'],10.0:['CANSADO'],12.86:['GESTÃO'],19.96:['CULTURA'],24.66:['TODO','MÊS'],41.52:['IA'],49.36:['SAÍ','DO','ACHISMO'],60.0:['EU']}
for t,ws in EMW.items():
    for i,w in enumerate(ws): st.append([w,t+0.18*i])
st.sort(key=lambda x:x[1])
def n(s): return re.sub(r'[^A-Z0-9]','',unicodedata.normalize('NFD',s.upper()).encode('ascii','ignore').decode())
B="""EU TINHA A|AGENDA LOTADA|E A CONTA VAZIA.|EU ERA O DONO|DA BARBEARIA|MAS NA PRÁTICA|EU ERA O FUNCIONÁRIO|MAIS CANSADO|EU COMECEI A ESTUDAR GESTÃO|FOI AÍ QUE EU ENTENDI|QUE PRA BARBEARIA CRESCER|NÃO PRECISA O DONO|CORTAR MAIS|A BARBEARIA CRESCE|COM CULTURA|REGRA CLARA|COM O TIME QUE SABE|O QUE FAZER|E O CLIENTE QUE VOLTA|TODO MÊS|NA ÉPOCA, ÉRAMOS|A MINHA ESPOSA|TATIANE NA RECEPÇÃO|HOJE SOMOS|ELA NA GESTÃO|E UM ASSISTENTE|E O FATURAMENTO|E HOJE EU TENHO|UMA VANTAGEM|QUE EU NÃO TINHA ANTES|QUANDO EU COMECEI|EU TENHO IA|ELA PUXA OS NÚMEROS|DA BARBEARIA|A PERFORMANCE|DE CADA BARBEIRO|E AONDE CADA UM|PRECISA MELHORAR|SAÍ DO ACHISMO|HOJE EU TENHO|OS INDICADORES|NA MINHA MÃO|AQUI EU VOU MOSTRAR|COMO EU FIZ|PRA DONO QUE QUER CRESCER|E BARBEIRO QUE|QUER GANHAR MAIS|ME SEGUE E|EU|VOCÊ ASSISTIU ESSE|VÍDEO ATÉ AQUI""".split('|')
p=0; out=[]
for b in B:
    toks=[n(x) for x in b.split()]
    j=p
    while j<len(st) and n(st[j][0])!=toks[0]: j+=1
    if j>=len(st): raise SystemExit('nao achei '+b)
    k=j; last=st[j][1]; used=0
    for tk in toks:
        while k<len(st) and n(st[k][0])!=tk and k-j<10: k+=1
        if k<len(st) and n(st[k][0])==tk: last=st[k][1]; k+=1
    out.append({'t':b,'a':round(st[j][1]-0.03,3),'last':last}); p=k
for i,o in enumerate(out):
    nxt=out[i+1]['a'] if i+1<len(out) else 62.36
    o['b']=round(min(nxt, max(o['last']+0.55, o['a']+0.5)) if nxt-o['last']>0.8 else nxt,3)
    del o['last']
# janelas especiais (cartão com fundo desfocado e texto gigante)
SP=[{'k':'hook','a':0.0,'b':3.0},
    {'k':'card','a':11.04,'b':12.12,'top':'HÁ','big':'1 ANO E MEIO'},
    {'k':'card','a':26.62,'b':27.62,'top':'ÉRAMOS','big':'2 BARBEIROS'},
    {'k':'giant','a':31.3,'b':32.64,'l':[['6','r'],['BARBEIROS','w']]},
    {'k':'giant','a':35.82,'b':37.52,'l':[['FATURAMENTO','w'],['3X','r'],['MAIOR','w']]}]
blk=[]
for o in out:
    for s in SP:
        if s['a']-0.05<o['a']<s['b']: o['a']=s['b']
    if o['b']-o['a']>=0.3: blk.append(o)
for o in blk:
    for s in SP:
        if o['a']<s['a']<o['b']: o['b']=s['a']
json.dump({'blocos':blk,'esp':SP},open('legenda6.json','w'),ensure_ascii=False,indent=0)
for o in blk: print(f"{o['a']:6.2f} {o['b']:6.2f}  {o['t']}")
