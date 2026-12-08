"""Part catalogue for VeloGPS: footprint, MPN, manufacturer and fab-stock code per part kind."""
R0402 = 'Resistor_SMD:R_0402_1005Metric'
R0603 = 'Resistor_SMD:R_0603_1608Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'

RES = {  # value -> (MPN, LCSC)
    '0R': ('0402WGF0000TCE', 'C17168'), '100R': ('0402WGF1000TCE', 'C25076'), '1k': ('0402WGF1001TCE', 'C11702'),
    '2k': ('0402WGF2001TCE', 'C4109'), '2.4k': ('0402WGF2401TCE', 'C25882'), '4.7k': ('0402WGF4701TCE', 'C25900'),
    '5.1k': ('0402WGF5101TCE', 'C25905'), '10k': ('0402WGF1002TCE', 'C25744'), '100k': ('0402WGF1003TCE', 'C25741'),
    '1M': ('0402WGF1004TCE', 'C26083'),
}
CAP = {  # value -> (MPN, LCSC, footprint, manufacturer)
    '100nF': ('CL05B104KO5NNNC', 'C1525', C0402, 'Samsung'), '1uF': ('CL05A105KA5NQNC', 'C52923', C0402, 'Samsung'),
    '4.7uF': ('CL05A475MP5NRNC', 'C23733', C0402, 'Samsung'), '10uF': ('CL10A106KP8NNNC', 'C19702', C0603, 'Samsung'),
    '22uF': ('CL10A226MQ8NRNC', 'C59461', C0603, 'Samsung'),
}

def R(value, dnp=False):
    if value == '47R':
        return dict(fp=R0603, fields={'MPN': '0603WAF470JT5E', 'LCSC': 'C23182', 'Manufacturer': 'UNI-ROYAL'}, dnp=dnp)
    mpn, lcsc = RES[value]
    return dict(fp=R0402, fields={'MPN': mpn, 'LCSC': lcsc, 'Manufacturer': 'UNI-ROYAL'}, dnp=dnp)

def C(value, dnp=False):
    if value == 'DNP':
        return dict(fp=C0402, fields={'MPN': '', 'LCSC': '', 'Note': 'RF tuning, not fitted'}, dnp=True)
    mpn, lcsc, fp, man = CAP[value]
    return dict(fp=fp, fields={'MPN': mpn, 'LCSC': lcsc, 'Manufacturer': man}, dnp=dnp)

def P(fp, mpn, lcsc, man, dnp=False, **extra):
    f = {'MPN': mpn, 'LCSC': lcsc, 'Manufacturer': man}
    f.update(extra)
    return dict(fp=fp, fields=f, dnp=dnp)

SOT23 = 'Package_TO_SOT_SMD:SOT-23'
AO3401 = P(SOT23, 'AO3401A', 'C347476', 'UMW')
AO3400 = P(SOT23, 'AO3400A', 'C347475', 'UMW')
