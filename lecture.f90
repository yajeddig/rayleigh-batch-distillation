SUBROUTINE LECTURE(NC,X,U,TEMP,PRESSION,PUISSANCE,Tbulle,Hvapo,Cpliq,Cpvap,COEFPSAT,C,ALPHA,RPAR)
  implicit none

  INTEGER :: i,j,k,nc
  DOUBLE PRECISION :: U,TEMP,Pression,PUISSANCE
  DOUBLE PRECISION, DIMENSION(1:2*NC) :: X
  DOUBLE PRECISION, DIMENSION(1:NC) :: Tbulle,Hvapo,Cpliq,Cpvap
  DOUBLE PRECISION, DIMENSION(1:NC,1:NC) :: C,ALPHA
  DOUBLE PRECISION, DIMENSION(1:5,1:NC) :: COEFPSAT
  DOUBLE PRECISION, DIMENSION (1:3+9*NC+2*NC*NC) :: RPAR





  OPEN(UNIT=12,FILE='X.txt',STATUS='old',ACTION='READ')
    READ(12,*) NC
    READ(12,*)
    do i = 1,2*nc
      READ(12,*) X(i)
    enddo
    READ(12,*)
    READ(12,*)U
    READ(12,*)
    READ(12,*)TEMP
    READ(12,*)PUISSANCE
    READ(12,*)
    READ(12,*)PRESSION
    READ(12,*)
    DO i=1,nc
      READ(12,*) Tbulle(i)
    enddo
    READ(12,*)
    do i=1,nc
      READ(12,*) Hvapo(i)
    enddo
    READ(12,*)
    do i=1,nc
      READ(12,*) Cpvap(i)
    enddo
    READ(12,*)
    do i=1,nc
      READ(12,*) Cpliq(i)
    enddo
    READ(12,*)
    READ(12,*)
    do i = 1,5
      READ(12,*) (COEFPSAT(i,j), j=1,NC)
    enddo
    READ(12,*)
    READ(12,*)
    do i = 1,nc
      READ(12,*) (C(i,j), j=1,nc)
    enddo
    READ(12,*)
    READ(12,*)
    do i = 1,nc
      READ(12,*) (ALPHA(i,j), j=1,nc)
    enddo




    RPAR(1)=Puissance
    RPAR(2)=Pression
    DO I =1,NC
      RPAR(2+I)=HVAPO(I)
      RPAR(2+NC+I)=CPVAP(I)
      RPAR(2+2*NC+I)=CPLIQ(I)
      DO J=1,5
        RPAR(2+3*NC+J+5*(I-1))=COEFPSAT(J,I)
      enddo
      DO J=1,NC
        RPAR(2+8*NC+J+3*(I-1))=C(J,I)
        RPAR(2+8*NC+NC*NC+J+3*(I-1))=ALPHA(J,I)
      ENDDO
    ENDDO
    do I=1,nc
      RPAR(2+NC*NC+12*NC-3+I)=TBULLE(I)
    ENDDO






  CLOSE(unit=12)
endsubroutine
