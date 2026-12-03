"""Read-only diagnostic: actual sticky CXPPMM plus separate field-local
collision observation. Never clear or write the emulated collision latch."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx';s=p.read_text()
a='#include "TIA.hxx"'
assert s.count(a)==1
s=s.replace(a,a+'\nstatic unsigned cabinFieldCollision = 0;\nstatic const bool cabinCollisionTrace = std::getenv("THECABIN_TIA_TRACE") != nullptr;\n',1)
a='''  myCollisionMask |= (
    myPlayer0.collision &
    myPlayer1.collision &
    myMissile0.collision &
    myMissile1.collision &
    myBall.collision &
    myPlayfield.collision
  );'''
b='''  const auto collisionBits = (
    myPlayer0.collision &
    myPlayer1.collision &
    myMissile0.collision &
    myMissile1.collision &
    myBall.collision &
    myPlayfield.collision
  );
  myCollisionMask |= collisionBits;
  if (cabinCollisionTrace && myFrameManager->isRendering()) {
    const auto row = myFrameManager->getY();
    if (row >= 78 && row < 178) cabinFieldCollision |= collisionBits;
  }'''
assert s.count(a)==1;s=s.replace(a,b,1)
a='''        ++cabinFrameIndex, static_cast<unsigned>(myFrontBufferScanlines), hex);'''
b=a+'''
    std::fprintf(stderr, "CABIN_CLATCH,%llu,%u,%u,%u\\n",
        cabinFrameIndex, static_cast<unsigned>(collCXPPMM()),
        static_cast<unsigned>((cabinFieldCollision & CollisionMask::player0 & CollisionMask::player1) != 0),
        cabinFieldCollision);
    cabinFieldCollision = 0;'''
assert s.count(a)==1;s=s.replace(a,b,1);p.write_text(s)
