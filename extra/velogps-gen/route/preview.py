# Copy of the work board without copper pours (zones), for reviewing the tracks themselves.
import pcbnew
def seq(x): return [x[i] for i in range(len(x))]
b = pcbnew.LoadBoard('/tmp/vgps/work/velogps.kicad_pcb')
for z in seq(b.Zones()):
    if not z.GetIsRuleArea():
        b.Remove(z)
pcbnew.SaveBoard('/tmp/vgps/preview/velogps.kicad_pcb', b)
print('preview saved')
