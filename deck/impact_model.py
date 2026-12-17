"""Vaada impact model. Writes research/impact_model.xlsx (live formulas) and exposes the same numbers to the deck.
Every input is a team assumption, flagged as such; to be replaced with pilot data."""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

# ---------------- inputs (team assumptions) ----------------
RATE   = 8.8      # illustrative premium, Rs per Rs 1 lakh of cover per month (24-year-old non-smoker, term to 60)
FP_LOAD= 0.08     # loading for the Future Proofing option
MIX    = {10:0.35, 50:0.45, 75:0.20}   # share choosing Rs 10L / 50L / 75L starting cover
STEP_L = 35       # average cover added at a step-up, Rs lakh
MAPS   = [300000, 1000000, 2000000]    # Promise Maps started, Y1..Y3
COMPLETE=0.55
CONV   = [0.03, 0.04, 0.05]            # map -> policy
STEPSH = [0.0, 0.10, 0.20]             # share of earlier cohorts that step up
COST   = [6, 4, 4]                     # programme cost, Rs crore
VNB    = 0.275                         # SBI Life FY26 VNB margin (company-wide, reported)
YONO_CR= 10.5                          # YONO registered users, crore (SBI Q1 FY27)

def compute(conv=CONV, maps=MAPS):
    avg_cover = sum(k*v for k,v in MIX.items())
    avg_prem  = 12*RATE*(1+FP_LOAD)*avg_cover
    step_prem = STEP_L*RATE*(1+FP_LOAD)*12
    rows=[]; cum_pol=0; cum_ape=0
    for i in range(3):
        pol = maps[i]*COMPLETE*conv[i]
        step_pol = STEPSH[i]*cum_pol
        ape_new = pol*avg_prem/1e7
        ape_step= step_pol*step_prem/1e7
        cover_new = pol*avg_cover/100      # Rs crore
        cover_step= step_pol*STEP_L/100
        cum_pol += pol; cum_ape += ape_new+ape_step
        rows.append(dict(maps=maps[i],pol=pol,step_pol=step_pol,ape_new=ape_new,ape_step=ape_step,ape=ape_new+ape_step,
                         cover=cover_new+cover_step,cost=COST[i],cum_ape=cum_ape))
    tot=dict(pol=sum(r['pol'] for r in rows),ape=sum(r['ape'] for r in rows),cover=sum(r['cover'] for r in rows),cost=sum(COST),
             maps=sum(maps),vnb=sum(r['ape'] for r in rows)*VNB)
    return dict(avg_cover=avg_cover,avg_prem=avg_prem,step_prem=step_prem,rows=rows,tot=tot,
                lifetime=avg_prem*36)

def write_xlsx(path):
    wb=Workbook(); ws=wb.active; ws.title="Model"
    H=Font(bold=True,color="FFFFFF"); HF=PatternFill("solid",fgColor="2F2A80"); IN=Font(color="0000FF"); B=Font(bold=True)
    thin=Side(style="thin",color="DDDDDD")
    def put(r,c,v,f=None,fmt=None):
        cell=ws.cell(r,c,v)
        if f: cell.font=f
        if fmt: cell.number_format=fmt
        return cell
    put(1,1,"Vaada impact model (SBI Life IdeationX 3.0, Team Challengers). Blue = team assumption, black = formula. Illustrative; replace with pilot data.",B)
    ws.merge_cells("A1:F1")
    put(3,1,"INPUTS",H).fill=HF; [setattr(ws.cell(3,c),'fill',HF) for c in range(1,7)]
    inp=[("Premium per Rs 1 lakh cover per month (Rs)",RATE,'0.0'),("Future Proofing loading",FP_LOAD,'0%'),("Share choosing Rs 10 lakh cover",MIX[10],'0%'),
         ("Share choosing Rs 50 lakh cover",MIX[50],'0%'),("Share choosing Rs 75 lakh cover",MIX[75],'0%'),("Step-up: average cover added (Rs lakh)",STEP_L,'0'),
         ("Map completion rate",COMPLETE,'0%'),("SBI Life FY26 VNB margin (reported)",VNB,'0.0%'),("YONO registered users (crore, SBI Q1 FY27)",YONO_CR,'0.0')]
    for i,(l,v,f) in enumerate(inp):
        put(4+i,1,l); put(4+i,2,v,IN,f)
    # derived
    put(14,1,"Average starting cover (Rs lakh)"); put(14,2,"=B6*10+B7*50+B8*75",None,'0.0')
    put(15,1,"Average annual premium (Rs)"); put(15,2,"=12*B4*(1+B5)*B14",None,'#,##0')
    put(16,1,"Step-up premium per year (Rs)"); put(16,2,"=B9*B4*(1+B5)*12",None,'#,##0')
    put(17,1,"Lifetime premium of one customer over 36 years (Rs, no inflation)"); put(17,2,"=B15*36",None,'#,##0')
    # yearly table
    r0=19
    for c,t in enumerate(["YEARLY","Year 1","Year 2","Year 3","3-year total"],1):
        x=put(r0,c,t,H); x.fill=HF
    labels=["Promise Maps started","Map-to-policy conversion","New policies","Share of earlier cohorts that step up","Step-up policies",
            "New-business APE (Rs crore)","Step-up APE (Rs crore)","Total APE (Rs crore)","New cover created (Rs crore)","Programme cost (Rs crore)","APE per Rs of cost (x)","First-year value at VNB margin (Rs crore)","Maps as % of YONO users"]
    for i,l in enumerate(labels): put(r0+1+i,1,l)
    cols="BCD"
    for j,c in enumerate(cols):
        put(r0+1,2+j,MAPS[j],IN,'#,##0'); put(r0+2,2+j,CONV[j],IN,'0.0%')
        put(r0+3,2+j,f"={c}{r0+1}*$B$10*{c}{r0+2}",None,'#,##0')
        put(r0+4,2+j,STEPSH[j],IN,'0%')
        prev="0" if j==0 else f"SUM($B{r0+3}:{cols[j-1]}{r0+3})"
        put(r0+5,2+j,f"={c}{r0+4}*{prev}",None,'#,##0')
        put(r0+6,2+j,f"={c}{r0+3}*$B$15/10000000",None,'0.00')
        put(r0+7,2+j,f"={c}{r0+5}*$B$16/10000000",None,'0.00')
        put(r0+8,2+j,f"={c}{r0+6}+{c}{r0+7}",B,'0.00')
        put(r0+9,2+j,f"=({c}{r0+3}*$B$14+{c}{r0+5}*$B$9)/100",None,'#,##0')
        put(r0+10,2+j,COST[j],IN,'0.0')
        put(r0+11,2+j,f"={c}{r0+8}/{c}{r0+10}",None,'0.0')
        put(r0+12,2+j,f"={c}{r0+8}*$B$11",None,'0.0')
        put(r0+13,2+j,f"={c}{r0+1}/($B$12*10000000)",None,'0.0%')
    for k,fmt in [(1,'#,##0'),(3,'#,##0'),(5,'#,##0'),(6,'0.00'),(7,'0.00'),(8,'0.00'),(9,'#,##0'),(10,'0.0'),(12,'0.0')]:
        put(r0+k,5,f"=SUM(B{r0+k}:D{r0+k})",B,fmt)
    put(r0+11,5,f"=E{r0+8}/E{r0+10}",B,'0.0'); put(r0+13,5,f"=E{r0+1}/($B$12*10000000)",B,'0.0%')
    # sensitivity on Year-3 map-to-policy conversion
    s0=r0+16
    for c,t in enumerate(["SENSITIVITY: Year-3 conversion","3%","5% (base)","7%"],1):
        x=put(s0,c,t,H); x.fill=HF
    put(s0+1,1,"Year-3 new policies")
    put(s0+2,1,"3-year APE (Rs crore)")
    for j,cv in enumerate([0.03,0.05,0.07]):
        put(s0+1,2+j,f"=D{r0+1}*$B$10*{cv}",None,'#,##0')
        put(s0+2,2+j,f"=E{r0+8}-D{r0+8}+(D{r0+1}*$B$10*{cv}*$B$15+D{r0+5}*$B$16)/10000000",None,'0.0')
    ws.column_dimensions['A'].width=62
    for c in "BCDEF": ws.column_dimensions[c].width=16
    wb.save(path)

if __name__=="__main__":
    out=pathlib.Path(__file__).resolve().parent.parent/"research"/"impact_model.xlsx"
    write_xlsx(out); m=compute()
    print("avg cover",m['avg_cover'],"avg prem",round(m['avg_prem']),"step prem",round(m['step_prem']),"lifetime",round(m['lifetime']))
    for r in m['rows']: print({k:round(v,2) for k,v in r.items()})
    print({k:round(v,2) for k,v in m['tot'].items()})
    for cv in (0.03,0.05,0.07):
        mm=compute(conv=[0.03,0.04,cv]); print(cv, round(mm['tot']['ape'],1), round(mm['rows'][2]['pol']))
