CmdZip PROC
        CMP tokCnt,3
        JAE CZ_START
        MOV DX,OFFSET msgUsage
        CALL PrintStr
        RET

CZ_START:
        CALL ResetTotals
        XOR AX,AX
        MOV zCount,AX
        MOV dupCount,AX
        MOV zOffLo,AX
        MOV zOffHi,AX
        MOV zCdLo,AX
        MOV zCdHi,AX

        CALL GetDosTime
        MOV zTime,AX
        CALL GetDosDate
        MOV zDate,AX

        MOV BX,1
        CALL GetTok
        MOV DX,SI

        PUSH DX
        MOV AX,3D00H
        INT 21H
        POP DX
        JC  CZ_NOT_EXISTS

        MOV BX,AX
        MOV AH,3EH
        INT 21H

        MOV DX,OFFSET msgArcExists
        CALL PrintStr
        RET

CZ_NOT_EXISTS:
        CMP AX,2
        JE  CZ_CREATE
        CMP AX,3
        JE  CZ_CREATE
        CALL IoFatal

CZ_CREATE:
        CALL CreateFile
        JNC CZ_CREATED
        CALL IoFatal

CZ_CREATED:
        MOV hArc,AX
        MOV curTok,2

CZ_NEXT:
        MOV AX,curTok
        CMP AX,tokCnt
        JAE CZ_CENTRAL
        MOV BX,AX
        CALL GetTok
        CALL ZipOneFile
        INC curTok
        JMP CZ_NEXT

CZ_CENTRAL:
        MOV AX,zOffLo
        MOV zeOffLo,AX
        MOV AX,zOffHi
        MOV zeOffHi,AX
        MOV zIdx,0

CZ_CLOOP:
        MOV AX,zIdx
        CMP AX,zCount
        JAE CZ_END
        CALL WriteCentralEntry
        INC zIdx
        JMP CZ_CLOOP

CZ_END:
        MOV AX,zCount
        MOV zeNum1,AX
        MOV zeNum2,AX
        MOV AX,zCdLo
        MOV zeSizeLo,AX
        MOV AX,zCdHi
        MOV zeSizeHi,AX

        MOV BX,hArc
        MOV CX,22
        MOV DX,OFFSET zEnd
        CALL WriteFile
        JNC CZ_CLOSE
        CALL IoFatal

CZ_CLOSE:
        MOV BX,hArc
        CALL CloseFile

        CMP zCount,0
        JNE CZ_PRINT

        MOV BX,1
        CALL GetTok
        MOV DX,SI
        MOV AH,41H
        INT 21H

        MOV DX,OFFSET msgZipEmpty
        CALL PrintStr
        RET

CZ_PRINT:
        CALL PrintTotals
        RET
CmdZip ENDP


ZipOneFile PROC
        CALL LoadInput
        JNC ZO_LOADED
        RET

ZO_LOADED:
        CMP zCount,14
        JB  ZO_ROOM
        RET

ZO_ROOM:
        MOV SI,OFFSET inBuf
        MOV CX,fileLen
        CALL CalcCrc

        MOV SI,curName
        CALL MakeEntryName
        CALL NameLen
        MOV curNameLen,CX

        CALL CheckDuplicate
        JC  ZO_DUPLICATE

        MOV AX,zCount
        MOV CL,5
        SHL AX,CL
        ADD AX,OFFSET zTab
        MOV recPtr,AX

        MOV SI,OFFSET eName
        MOV DI,AX
        MOV CX,13
        REP MOVSB

        MOV SI,recPtr
        MOV AX,curNameLen
        MOV [SI+Z_NLEN],AL

        MOV AX,crcLo
        MOV [SI+Z_CRC],AX
        MOV AX,crcHi
        MOV [SI+Z_CRC+2],AX

        MOV AX,fileLen
        MOV [SI+Z_SIZE],AX
        MOV WORD PTR [SI+Z_SIZE+2],0

        MOV AX,zOffLo
        MOV [SI+Z_OFF],AX
        MOV AX,zOffHi
        MOV [SI+Z_OFF+2],AX

        MOV AX,zTime
        MOV zlTime,AX
        MOV AX,zDate
        MOV zlDate,AX

        MOV AX,crcLo
        MOV zlCrcLo,AX
        MOV AX,crcHi
        MOV zlCrcHi,AX

        MOV AX,fileLen
        MOV zlCSzLo,AX
        MOV zlUSzLo,AX

        MOV AX,curNameLen
        MOV zlNLen,AX

        MOV BX,hArc
        MOV CX,30
        MOV DX,OFFSET zLoc
        CALL WriteFile
        JNC ZO_NAME
        CALL IoFatal

ZO_NAME:
        MOV BX,hArc
        MOV CX,curNameLen
        MOV DX,OFFSET eName
        CALL WriteFile
        JNC ZO_DATA
        CALL IoFatal

ZO_DATA:
        MOV CX,fileLen
        CMP CX,0
        JE  ZO_AFTER

        MOV BX,hArc
        MOV DX,OFFSET inBuf
        CALL WriteFile
        JNC ZO_AFTER
        CALL IoFatal

ZO_AFTER:
        MOV AX,30
        ADD AX,curNameLen
        ADD AX,fileLen
        ADD zOffLo,AX
        ADC zOffHi,0

        INC zCount

        MOV eMethod,0
        MOV AX,fileLen
        MOV dataLen,AX
        MOV eOrgLo,AX
        MOV eCmpLo,AX
        MOV eOrgHi,0
        MOV eCmpHi,0

        MOV AX,crcLo
        MOV eCrcLo,AX
        MOV AX,crcHi
        MOV eCrcHi,AX

        CALL PrintEntryLine
        CALL AddTotals
        CALL RegisterDuplicate
        RET

ZO_DUPLICATE:
        MOV DX,OFFSET msgDuplicate
        CALL PrintStr
        MOV DX,OFFSET eName
        CALL PrintAsciiz
        CALL PrintCRLF
        RET

ZipOneFile ENDP


WriteCentralEntry PROC
        MOV AX,zIdx
        MOV CL,5
        SHL AX,CL
        ADD AX,OFFSET zTab
        MOV recPtr,AX
        MOV SI,AX

        MOV AX,zTime
        MOV zcTime,AX
        MOV AX,zDate
        MOV zcDate,AX

        MOV AX,[SI+Z_CRC]
        MOV zcCrcLo,AX
        MOV AX,[SI+Z_CRC+2]
        MOV zcCrcHi,AX

        MOV AX,[SI+Z_SIZE]
        MOV zcCSzLo,AX
        MOV zcUSzLo,AX

        MOV AX,[SI+Z_SIZE+2]
        MOV zcCSzHi,AX
        MOV zcUSzHi,AX

        MOV AX,[SI+Z_OFF]
        MOV zcOffLo,AX
        MOV AX,[SI+Z_OFF+2]
        MOV zcOffHi,AX

        XOR AX,AX
        MOV AL,[SI+Z_NLEN]
        MOV zcNLen,AX
        MOV curNameLen,AX

        MOV BX,hArc
        MOV CX,46
        MOV DX,OFFSET zCen
        CALL WriteFile
        JNC WC_NAME
        CALL IoFatal

WC_NAME:
        MOV BX,hArc
        MOV CX,curNameLen
        MOV DX,recPtr
        CALL WriteFile
        JNC WC_SIZE
        CALL IoFatal

WC_SIZE:
        MOV AX,46
        ADD AX,curNameLen
        ADD zCdLo,AX
        ADC zCdHi,0
        RET

WriteCentralEntry ENDP


; Detect archive type from the first four bytes. AL=1 for ARC1, AL=2 for ZIP.
DetectArchive PROC
        MOV BX,1
        CALL GetTok
        MOV DX,SI
        CALL OpenRead
        JNC DA_OPEN
        CALL IoFatal
DA_OPEN:
        MOV hArc,AX
        MOV BX,AX
        MOV CX,4
        MOV DX,OFFSET magicBuf
        CALL ReadFile
        MOV zipReadCount,AX
        MOV BX,hArc
        CALL CloseFile

        CMP zipReadCount,4
        JNE DA_UNKNOWN

        MOV SI,OFFSET magicBuf
        MOV DI,OFFSET magic
        MOV CX,4
        REPE CMPSB
        JE  DA_ARC

        CMP BYTE PTR magicBuf,'P'
        JNE DA_UNKNOWN
        CMP BYTE PTR magicBuf+1,'K'
        JNE DA_UNKNOWN
        MOV AL,2
        RET
DA_ARC:
        MOV AL,1
        RET
DA_UNKNOWN:
        MOV DX,OFFSET msgUnknownArchive
        CALL FatalMsg
DetectArchive ENDP


OpenZipArchive PROC
        MOV BX,1
        CALL GetTok
        MOV DX,SI
        CALL OpenRead
        JNC OZA_OPEN
        CALL IoFatal
OZA_OPEN:
        MOV hArc,AX
        RET
OpenZipArchive ENDP


; Read one local-file header. Returns AX=1 for a file, AX=0 at central
; directory / end record. This engine intentionally accepts Stored entries
; with no encryption or data descriptor; these are the entries madBot creates.
ReadZipLocalHeader PROC
        MOV BX,hArc
        MOV CX,30
        MOV DX,OFFSET zLoc
        CALL ReadFile
        MOV zipReadCount,AX
        CMP AX,0
        JE  RZLH_END
        CMP BYTE PTR zlSig,'P'
        JNE RZLH_BAD
        CMP BYTE PTR zlSig+1,'K'
        JNE RZLH_BAD

        MOV AX,WORD PTR zlSig+2
        CMP AX,0403H
        JE  RZLH_LOCAL
        CMP AX,0201H
        JE  RZLH_END
        CMP AX,0605H
        JE  RZLH_END
        JMP RZLH_BAD

RZLH_LOCAL:
        CMP zipReadCount,30
        JNE RZLH_BAD
        CMP zlFlag,0
        JNE RZLH_UNSUPPORTED
        CMP zlMeth,0
        JNE RZLH_UNSUPPORTED
        CMP zlCSzHi,0
        JNE RZLH_UNSUPPORTED
        CMP zlUSzHi,0
        JNE RZLH_UNSUPPORTED
        MOV AX,zlCSzLo
        CMP AX,MAXFILE
        JA  RZLH_UNSUPPORTED
        CMP AX,zlUSzLo
        JNE RZLH_UNSUPPORTED

        MOV AX,zlUSzLo
        MOV eOrgLo,AX
        MOV eCmpLo,AX
        MOV WORD PTR eOrgHi,0
        MOV WORD PTR eCmpHi,0
        MOV AX,zlCrcLo
        MOV eCrcLo,AX
        MOV AX,zlCrcHi
        MOV eCrcHi,AX
        MOV eMethod,0

        MOV AX,zlNLen
        CMP AX,0
        JE  RZLH_UNSUPPORTED
        CMP AX,12
        JA  RZLH_UNSUPPORTED
        MOV curNameLen,AX

        MOV DI,OFFSET eName
        MOV CX,13
        XOR AL,AL
        REP STOSB

        MOV BX,hArc
        MOV CX,curNameLen
        MOV DX,OFFSET eName
        CALL ReadFile
        CMP AX,curNameLen
        JNE RZLH_BAD

        CALL ValidateZipName
        JC  RZLH_UNSAFE

        MOV BX,hArc
        MOV AX,4201H
        XOR CX,CX
        MOV DX,zlXLen
        INT 21H
        JC  RZLH_IOERR

        MOV AX,1
        RET

RZLH_END:
        XOR AX,AX
        RET

RZLH_UNSUPPORTED:
        MOV DX,OFFSET msgZipUnsupported
        CALL FatalMsg
RZLH_UNSAFE:
        MOV DX,OFFSET msgZipUnsafeName
        CALL FatalMsg
RZLH_BAD:
        MOV DX,OFFSET msgBad
        CALL FatalMsg
RZLH_IOERR:
        CALL IoFatal
ReadZipLocalHeader ENDP


; Reject path components and characters that could escape the extraction
; directory or be interpreted as DOS wildcards/device syntax.
ValidateZipName PROC
        PUSH AX
        PUSH CX
        PUSH SI
        MOV SI,OFFSET eName
        MOV CX,curNameLen
VZN_LOOP:
        MOV AL,[SI]
        CMP AL,32
        JB  VZN_BAD
        CMP AL,'/'
        JE  VZN_BAD
        CMP AL,'\'
        JE  VZN_BAD
        CMP AL,':'
        JE  VZN_BAD
        CMP AL,'*'
        JE  VZN_BAD
        CMP AL,'?'
        JE  VZN_BAD
        CMP AL,'"'
        JE  VZN_BAD
        CMP AL,'<'
        JE  VZN_BAD
        CMP AL,'>'
        JE  VZN_BAD
        CMP AL,'|'
        JE  VZN_BAD
        INC SI
        LOOP VZN_LOOP

        CMP curNameLen,1
        JNE VZN_NOT_DOT
        CMP BYTE PTR eName,'.'
        JE  VZN_BAD
VZN_NOT_DOT:
        CMP curNameLen,2
        JNE VZN_TRAILING
        CMP WORD PTR eName,2E2EH
        JE  VZN_BAD
VZN_TRAILING:
        MOV SI,OFFSET eName
        ADD SI,curNameLen
        DEC SI
        CMP BYTE PTR [SI],'.'
        JE  VZN_BAD
        CMP BYTE PTR [SI],' '
        JE  VZN_BAD
VZN_OK:
        CLC
        JMP VZN_EXIT
VZN_BAD:
        STC
VZN_EXIT:
        POP SI
        POP CX
        POP AX
        RET
ValidateZipName ENDP


SkipZipData PROC
        MOV BX,hArc
        MOV AX,4201H
        MOV CX,eCmpHi
        MOV DX,eCmpLo
        INT 21H
        JC  SZD_IOERR
        RET
SZD_IOERR:
        CALL IoFatal
SkipZipData ENDP


CmdZipList PROC
        CALL ResetTotals
        CALL OpenZipArchive
        MOV DX,OFFSET msgListHdr
        CALL PrintStr
CZL_LOOP:
        CALL ReadZipLocalHeader
        OR  AX,AX
        JZ  CZL_DONE

        CALL PrintEntryLine
        MOV AX,eOrgLo
        ADD totOrgLo,AX
        ADC totOrgHi,0
        MOV AX,eCmpLo
        ADD totCmpLo,AX
        ADC totCmpHi,0
        INC okCount

        CALL SkipZipData
        JMP CZL_LOOP
CZL_DONE:
        MOV BX,hArc
        CALL CloseFile
        CALL PrintTotals
        RET
CmdZipList ENDP


CmdZipExtract PROC
        CALL ResetTotals
        MOV dupCount,0
        CALL OpenZipArchive
CZX_LOOP:
        CALL ReadZipLocalHeader
        OR  AX,AX
        JZ  CZX_DONE

        MOV CX,eCmpLo
        CMP CX,0
        JE  CZX_DATA_READY
        MOV BX,hArc
        MOV DX,OFFSET inBuf
        CALL ReadFile
        CMP AX,eCmpLo
        JNE CZX_DAMAGED
CZX_DATA_READY:
        MOV SI,OFFSET inBuf
        MOV CX,eOrgLo
        CALL CalcCrc
        MOV AX,crcLo
        CMP AX,eCrcLo
        JNE CZX_CRC_BAD
        MOV AX,crcHi
        CMP AX,eCrcHi
        JNE CZX_CRC_BAD

        CALL CheckDuplicate
        JC  CZX_DUPLICATE

        MOV DX,OFFSET eName
        MOV AX,3D00H
        INT 21H
        JC  CZX_CREATE
        MOV BX,AX
        CALL CloseFile
        MOV DX,OFFSET msgFileExists
        CALL PrintStr
        MOV SI,OFFSET eName
        CALL PrintAsciiz
        CALL PrintCRLF
        INC badCount
        JMP CZX_LOOP

CZX_CREATE:
        CMP AX,2
        JE  CZX_CREATE_NEW
        CMP AX,3
        JE  CZX_CREATE_NEW
        CALL IoFatal
CZX_CREATE_NEW:
        MOV DX,OFFSET eName
        CALL CreateFile
        JNC CZX_CREATED
        CALL IoFatal
CZX_CREATED:
        MOV hOut,AX
        MOV CX,eOrgLo
        CMP CX,0
        JE  CZX_CLOSE
        MOV BX,hOut
        MOV DX,OFFSET inBuf
        CALL WriteFile
        JNC CZX_CLOSE
        CALL IoFatal
CZX_CLOSE:
        MOV BX,hOut
        CALL CloseFile
        CALL RegisterDuplicate

        MOV AX,eOrgLo
        ADD totOrgLo,AX
        ADC totOrgHi,0
        MOV AX,eCmpLo
        ADD totCmpLo,AX
        ADC totCmpHi,0
        INC okCount
        MOV DX,OFFSET msgExtr
        CALL PrintStr
        MOV SI,OFFSET eName
        CALL PrintAsciiz
        MOV DX,OFFSET msgOk
        CALL PrintStr
        JMP CZX_LOOP

CZX_CRC_BAD:
        MOV DX,OFFSET msgExtr
        CALL PrintStr
        MOV SI,OFFSET eName
        CALL PrintAsciiz
        CALL PrintCRLF
        MOV DX,OFFSET msgCrcBad
        CALL PrintStr
        INC badCount
        JMP CZX_LOOP

CZX_DUPLICATE:
        MOV DX,OFFSET msgDuplicate
        CALL PrintStr
        MOV SI,OFFSET eName
        CALL PrintAsciiz
        CALL PrintCRLF
        INC badCount
        JMP CZX_LOOP

CZX_DAMAGED:
        MOV DX,OFFSET msgBad
        CALL FatalMsg

CZX_DONE:
        MOV BX,hArc
        CALL CloseFile
        CALL PrintTotals
        CMP badCount,0
        JE  CZX_RET
        MOV DX,OFFSET msgBadCnt
        CALL PrintStr
        MOV AX,badCount
        XOR DX,DX
        XOR CX,CX
        CALL PrintDecW
        CALL PrintCRLF
CZX_RET:
        RET
CmdZipExtract ENDP
