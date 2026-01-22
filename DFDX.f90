SUBROUTINE DFDX(N,T,X,XDOT,P,LROWP,ML,MU,RPAR,LRP,IPAR,LIP)
  IMPLICIT none
  integer:: N,nc,lip,lrp,i,j,LROWP,ml,mu
  double precision :: temp,pression,tbulle,t,hliq,puissance
  double precision, dimension(N):: X, XDOT, F
  double precision, dimension(LRP):: RPAR
  INTEGER, dimension(lip):: IPAR
  DOUBLE PRECISION, DIMENSION(1:LROWP,1:N) :: P

ENDSUBROUTINE
