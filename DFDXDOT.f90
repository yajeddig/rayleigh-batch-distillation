SUBROUTINE DFDXDOT(N,T,X,XDOT,Q,LROWQ,ML,MU,RPAR,LRP,IPAR,LIP)
  IMPLICIT none
  integer:: N,nc,lip,lrp,i,j,LROWQ,ml,mu
  double precision :: temp,pression,tbulle,t,hliq,puissance
  double precision, dimension(N):: X, XDOT, F
  double precision, dimension(LRP):: RPAR
  INTEGER, dimension(lip):: IPAR
  DOUBLE PRECISION, DIMENSION(1:LROWQ,1:N) :: Q
ENDSUBROUTINE
