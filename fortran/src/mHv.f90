subroutine mHv(X,hvap,hvapo,CPliq,CPVAP,Tbulle,TEMP,NC)
  implicit NONE

  DOUBLE PRECISION,DIMENSION(2*NC+4) :: X
  DOUBLE PRECISION,DIMENSION(NC) :: CPliq, Cpvap,hvapo,Tbulle
  DOUBLE PRECISION :: Tref,hvap,temp
  INTEGER :: i,NC

  hvap=0
  Tref = 298.15


  do i=1,NC
    hvap= hvap+ X(i+NC)*CPliq(i)*(Tbulle(i)-Tref) + X(NC+i)*CPvap(i)*(TEMP-Tbulle(i)) + X(NC+i)*Hvapo(i)
  enddo
endsubroutine
