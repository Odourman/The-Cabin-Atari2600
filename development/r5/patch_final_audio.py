"""Append read-only AUDC/AUDF/AUDV write telemetry to the pinned Stella source."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx'
s=p.read_text()
for reg in ('AUDC0','AUDC1','AUDF0','AUDF1','AUDV0','AUDV1'):
    n='    case '+reg+':\n    {\n'
    assert s.count(n)==1,reg
    extra='      if (std::getenv("THECABIN_TIA_TRACE") != nullptr) std::fprintf(stderr, "CABIN_AUDIO,'+reg+',%u,%llu\\n", static_cast<unsigned>(value), static_cast<unsigned long long>(mySystem->cycles()));\n'
    s=s.replace(n,n+extra,1)
p.write_text(s)
