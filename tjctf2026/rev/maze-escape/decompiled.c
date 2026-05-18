// === FUNC 0x101000 (_DT_INIT) ===

void _DT_INIT(void)

{
  if (PTR___gmon_start___00104fe8 != (undefined *)0x0) {
    (*(code *)PTR___gmon_start___00104fe8)();
  }
  return;
}



// === FUNC 0x101020 (FUN_00101020) ===

void FUN_00101020(void)

{
  (*(code *)PTR_00104f68)();
  return;
}



// === FUNC 0x101100 (FUN_00101100) ===

void FUN_00101100(void)

{
  (*(code *)PTR___cxa_finalize_00104ff8)();
  return;
}



// === FUNC 0x1011e0 (FUN_001011e0) ===

undefined4 FUN_001011e0(void)

{
  long lVar1;
  long lVar2;
  long lVar3;
  long lVar4;
  long lVar5;
  long lVar6;
  long lVar7;
  long lVar8;
  long lVar9;
  byte bVar10;
  byte bVar11;
  undefined uVar12;
  short sVar13;
  ushort uVar14;
  undefined2 uVar15;
  short sVar16;
  short sVar17;
  byte bVar18;
  char cVar19;
  int iVar20;
  uint uVar21;
  uint uVar22;
  uint uVar23;
  undefined4 uVar24;
  byte bVar29;
  char *pcVar25;
  size_t sVar26;
  ulong uVar27;
  ulong uVar28;
  sbyte sVar30;
  byte bVar31;
  uint uVar32;
  ulong uVar33;
  long lVar34;
  long lVar35;
  char extraout_DL;
  char extraout_DL_00;
  uint uVar36;
  int extraout_EDX;
  uint uVar37;
  long lVar38;
  ulong uVar39;
  long lVar40;
  byte bVar41;
  ushort uVar42;
  int *piVar43;
  byte *pbVar44;
  ulong uVar45;
  ulong uVar46;
  undefined *puVar47;
  byte *pbVar48;
  undefined8 *puVar49;
  long lVar50;
  short sVar51;
  uint uVar52;
  uint uVar53;
  void *__ptr;
  ulong uVar54;
  int *__ptr_00;
  ulong uVar55;
  int iVar56;
  ulong uVar57;
  long in_FS_OFFSET;
  undefined auVar58 [16];
  unkbyte10 Var59;
  int *local_448;
  ulong local_440;
  void *local_438;
  undefined8 local_430;
  undefined local_428 [16];
  undefined local_418 [16];
  undefined local_408 [16];
  undefined local_3f8 [16];
  undefined local_3e8 [16];
  undefined local_3d8 [16];
  undefined local_3c8 [16];
  undefined local_3b8 [16];
  undefined8 local_3a8;
  ulong local_3a0;
  ulong local_398;
  undefined local_390 [37];
  byte local_36b [35];
  long local_348;
  long local_340;
  long local_338;
  long local_330;
  long local_328;
  long local_320;
  long local_318;
  long local_310;
  long local_308;
  long local_300;
  long local_2f8;
  long local_2f0;
  long local_2e8;
  long local_2e0;
  uint local_2d8;
  undefined local_2c8 [16];
  undefined local_2b8 [16];
  undefined8 local_2a8;
  undefined8 uStack_2a0;
  undefined8 local_298;
  undefined8 uStack_290;
  undefined local_288 [16];
  undefined local_278 [16];
  undefined local_268 [16];
  undefined local_258 [16];
  byte local_248 [6];
  byte local_242 [250];
  undefined8 local_148;
  undefined8 uStack_140;
  undefined8 local_138;
  undefined8 uStack_130;
  long local_40;
  
  bVar29 = 0;
  local_40 = *(long *)(in_FS_OFFSET + 0x28);
  puts("maze telemetry r11.0");
  puts("enter route:");
  pcVar25 = fgets((char *)local_248,0x100,stdin);
  if (pcVar25 != (char *)0x0) {
    uVar23 = 0xc0dec0de;
    sVar26 = strcspn((char *)local_248,"\n");
    iVar56 = 0;
    uVar37 = 0x91e10da5;
    uVar36 = 0x1f123bb5;
    local_248[sVar26] = 0;
    uVar22 = 0xa3c59ac3;
    local_448 = (int *)0x0;
    local_440 = 0;
    local_288 = (undefined  [16])0x0;
    local_278 = (undefined  [16])0x0;
    local_268 = (undefined  [16])0x0;
    local_258 = (undefined  [16])0x0;
    local_428 = (undefined  [16])0x0;
    local_418 = (undefined  [16])0x0;
    local_408 = (undefined  [16])0x0;
    local_3f8 = (undefined  [16])0x0;
    local_3e8 = (undefined  [16])0x0;
    local_3d8 = (undefined  [16])0x0;
    local_3c8 = (undefined  [16])0x0;
    local_3b8 = (undefined  [16])0x0;
    local_2c8 = (undefined  [16])0x0;
    local_2b8 = (undefined  [16])0x0;
    uVar52 = 0;
    do {
      local_438 = (void *)0x0;
      local_430 = 0;
      __snprintf_chk(&local_148,0x40,2,0x40,"breadcrumbs/breadcrumb_%02d.bin");
      iVar20 = FUN_00102310(&local_148,&local_438,&local_430);
      if (iVar20 == 0) goto LAB_0010217d;
      uVar57 = (ulong)uVar52;
      uVar27 = 0;
      iVar20 = uVar52 * 0x83;
      uVar21 = uVar52 + 1;
      uVar54 = (ulong)(uVar21 * 0x10101);
      __ptr = local_438;
      while( true ) {
        auVar58 = FUN_001022b0(uVar27 & 0xffffffff);
        uVar27 = auVar58._0_8_;
        if (auVar58[0] == '\0') break;
        uVar32 = (uint)*(byte *)((long)__ptr + auVar58._8_8_) + iVar20;
        iVar20 = iVar20 + 0x11;
        uVar53 = uVar32 & 0xff;
        sVar30 = ((byte)uVar32 & 7) + 1;
        uVar22 = uVar53 + uVar23 ^ uVar22;
        uVar22 = (uVar22 << sVar30 | uVar22 >> 0x20 - sVar30) + 0x9e3779b9;
        uVar36 = (uVar53 ^ uVar22) + uVar36;
        sVar30 = ((byte)(uVar22 >> 0x1b) & 0xf) + 1;
        uVar36 = (uVar36 >> sVar30 | uVar36 << 0x20 - sVar30) ^ 0x85ebca6b;
        uVar37 = uVar37 * 0x45d9f3b + (int)uVar54 + uVar53 + uVar36;
        uVar23 = uVar53 * 0x101 ^ uVar23 ^ uVar37;
        bVar10 = (char)uVar57 + auVar58[8] & 0x1f;
        uVar23 = uVar23 << bVar10 | uVar23 >> 0x20 - bVar10;
        uVar27 = auVar58._8_8_ + 1;
        local_2c8[iVar56 + auVar58._8_4_ & 0x1f] =
             local_2c8[iVar56 + auVar58._8_4_ & 0x1f] ^
             (byte)uVar22 ^ (byte)uVar36 ^ (byte)uVar37 ^ (byte)uVar23;
      }
      lVar38 = 0;
      iVar20 = (uVar52 & 0xff) * 0xb;
      do {
        bVar11 = (byte)lVar38;
        cVar19 = (char)uVar27;
        uVar27 = (ulong)((int)uVar27 + (uVar52 & 0xff));
        bVar10 = (byte)iVar20;
        iVar20 = iVar20 + 0x1d;
        local_2c8[lVar38] =
             local_2c8[lVar38] + cVar19 + 'I' +
             ((byte)(uVar36 >> (bVar11 + 3 & 7)) ^ (byte)(uVar22 >> (bVar11 & 7)) ^
              (byte)(uVar37 >> (bVar11 + 5 & 7)) ^ (byte)(uVar23 >> (bVar11 + 1 & 7))) ^ bVar10;
        lVar38 = lVar38 + 1;
      } while (lVar38 != 0x20);
      iVar56 = iVar56 + 0x11;
      free(__ptr);
      uVar52 = uVar21;
    } while (uVar21 != 0xb);
    local_2a8 = local_2c8._0_8_;
    uStack_2a0 = local_2c8._8_8_;
    local_298 = local_2b8._0_8_;
    uStack_290 = local_2b8._8_8_;
    iVar56 = FUN_00102310("maze_core.bin",&local_448,&local_440);
    if (iVar56 != 0) {
      local_148 = local_2c8._0_8_;
      uStack_140 = local_2c8._8_8_;
      local_138 = local_2b8._0_8_;
      uStack_130 = local_2b8._8_8_;
      uVar57 = local_440;
      __ptr_00 = local_448;
      uVar22 = FUN_001022c0(&local_148,0x20);
      uVar22 = uVar22 ^ 0xa5f19d27;
      if (uVar57 != 0) {
        uVar52 = 0x25;
        uVar27 = 0;
        do {
          uVar23 = (uint)uVar27;
          bVar18 = (byte)uVar27;
          bVar10 = *(byte *)((long)&local_148 + (ulong)(uVar23 & 0x1f));
          bVar11 = *(byte *)((long)&local_148 + (ulong)(uVar23 + 7 & 0x1f));
          uVar36 = uVar22 >> 0x18 ^ (uint)bVar10 ^ uVar52;
          uVar52 = uVar52 + 0x71;
          bVar41 = *(byte *)((long)&local_148 + (ulong)(uVar23 + 0x13 & 0x1f));
          bVar31 = (byte)(uVar27 >> 1) & 7;
          uVar36 = (byte)(bVar11 << (bVar18 & 7) | bVar11 >> 8 - (bVar18 & 7)) ^ uVar36 ^
                   (uint)(byte)(bVar41 << bVar31 | bVar41 >> 8 - bVar31);
          bVar41 = (byte)uVar36;
          *(byte *)((long)__ptr_00 + uVar27) = *(byte *)((long)__ptr_00 + uVar27) ^ bVar41;
          uVar22 = *(byte *)((long)&local_148 + (ulong)(uVar23 + 3 & 0x1f)) ^ uVar22 ^ uVar36 & 0xff
          ;
          sVar30 = ((bVar41 ^ bVar18) & 0xf) + 1;
          uVar22 = (uVar22 << sVar30 | uVar22 >> 0x20 - sVar30) + 0x9e3779b9 + uVar23;
          bVar11 = (byte)uVar22;
          *(byte *)((long)&local_148 + (ulong)(uVar23 & 0x1f)) =
               bVar10 + (char)(uVar27 >> 2) + bVar41 + bVar11;
          uVar27 = uVar27 + 1;
          pbVar44 = (byte *)((long)&local_148 + (ulong)(uVar23 + 0xb & 0x1f));
          *pbVar44 = *pbVar44 ^ (bVar11 << (bVar18 & 7) | bVar11 >> 8 - (bVar18 & 7));
        } while (uVar57 != uVar27);
        if (0x2f < uVar57) {
          uVar46 = (ulong)*(ushort *)(__ptr_00 + 5);
          sVar13 = *(short *)(__ptr_00 + 3);
          sVar51 = *(short *)((long)__ptr_00 + 10);
          uVar14 = *(ushort *)(__ptr_00 + 2);
          uVar55 = (ulong)uVar14;
          uVar15 = *(undefined2 *)((long)__ptr_00 + 6);
          sVar16 = *(short *)(__ptr_00 + 4);
          iVar56 = *__ptr_00;
          sVar17 = *(short *)(__ptr_00 + 1);
          bVar10 = *(byte *)((long)__ptr_00 + 0xe);
          uVar12 = *(undefined *)((long)__ptr_00 + 0xf);
          uVar42 = *(ushort *)((long)__ptr_00 + 0x12);
          bVar11 = *(byte *)((long)__ptr_00 + 0x16);
          local_3a8 = CONCAT62(CONCAT42(CONCAT22(*(ushort *)(__ptr_00 + 5),sVar51),uVar14),uVar15);
          cVar19 = *(char *)((long)__ptr_00 + 0x17);
          uVar27 = FUN_00102300(__ptr_00 + 6,uVar42,uVar46);
          local_3a0 = uVar27;
          Var59 = FUN_00102300(__ptr_00 + 8);
          uVar54 = (ulong)Var59;
          local_398 = uVar54;
          if (((((iVar56 == 0x38565a4d) && (sVar17 == 3)) &&
               (sVar13 == 0xb && (cVar19 == '\0' && CONCAT11(uVar12,bVar10 | bVar11) == 0))) &&
              ((sVar51 == 0xfb && ((ushort)(uVar14 - 1) < 0x20)))) &&
             ((sVar16 == 0x25 &&
              ((uVar22 = (uint)uVar14, uVar42 == (ushort)((uVar14 - 1) * uVar22 >> 1) &&
               ((ushort)((short)((unkuint10)Var59 >> 0x40) - 1U) < uVar14)))))) {
            uVar28 = (ulong)uVar42;
            if (uVar55 * 9 + 0x55 + uVar28 * 3 + uVar55 * uVar55 + uVar46 * 4 <= uVar57) {
              piVar43 = __ptr_00 + 10;
              puVar47 = local_390;
              for (lVar38 = 0x25; lVar38 != 0; lVar38 = lVar38 + -1) {
                *puVar47 = *(undefined *)piVar43;
                piVar43 = (int *)((long)piVar43 + (ulong)bVar29 * -2 + 1);
                puVar47 = puVar47 + (ulong)bVar29 * -2 + 1;
              }
              lVar38 = (long)__ptr_00 + uVar55 + 0x4d;
              pbVar44 = (byte *)((long)__ptr_00 + 0x4d);
              pbVar48 = local_36b;
              for (uVar33 = uVar55; uVar33 != 0; uVar33 = uVar33 - 1) {
                *pbVar48 = *pbVar44;
                pbVar44 = pbVar44 + (ulong)bVar29 * -2 + 1;
                pbVar48 = pbVar48 + (ulong)bVar29 * -2 + 1;
              }
              lVar34 = uVar55 + uVar55 + 0x4d;
              lVar50 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar55;
              lVar1 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar55;
              lVar2 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar55;
              lVar3 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar55;
              lVar4 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar55;
              lVar5 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar28;
              lVar6 = (long)__ptr_00 + lVar34;
              lVar34 = lVar34 + uVar28;
              local_2e8 = uVar28 + lVar34;
              lVar7 = (long)__ptr_00 + local_2e8;
              local_2e8 = local_2e8 + uVar55 * uVar55;
              lVar34 = (long)__ptr_00 + lVar34;
              lVar8 = (long)__ptr_00 + local_2e8;
              local_2e8 = local_2e8 + uVar55;
              lVar9 = (long)__ptr_00 + local_2e8;
              local_2e8 = local_2e8 + uVar55;
              lVar40 = uVar46 * 4 + local_2e8;
              local_2e8 = (long)__ptr_00 + local_2e8;
              uVar52 = *(uint *)((long)__ptr_00 + lVar40);
              uVar46 = (ulong)uVar52;
              local_348 = lVar38;
              local_340 = lVar50;
              local_338 = lVar1;
              local_330 = lVar2;
              local_328 = lVar3;
              local_320 = lVar4;
              local_318 = lVar5;
              local_310 = lVar6;
              local_308 = lVar34;
              local_300 = lVar7;
              local_2f8 = lVar8;
              local_2f0 = lVar9;
              if (0x7ff < uVar52) {
                lVar40 = lVar40 + 4;
                lVar35 = lVar40 + uVar46;
                if (uVar57 == lVar35 + 4U) {
                  lVar40 = lVar40 + (long)__ptr_00;
                  uVar57 = (ulong)*(uint *)((long)__ptr_00 + lVar35);
                  local_2e0 = lVar40;
                  local_2d8 = uVar52;
                  uVar23 = FUN_001022c0(__ptr_00);
                  cVar19 = FUN_001022b0(uVar57 & 0xffffffff,uVar23 ^ 0x6a0f5b1d);
                  if (cVar19 == '\0') {
                    cVar19 = FUN_001022b0(sVar26 & 0xffffffff,uVar15);
                    if (cVar19 == '\0') {
                      puVar49 = &local_148;
                      for (lVar35 = 0x20; lVar35 != 0; lVar35 = lVar35 + -1) {
                        *puVar49 = 0xffffffffffffffff;
                        puVar49 = puVar49 + (ulong)bVar29 * -2 + 1;
                      }
                      lVar35 = 0;
                      do {
                        *(char *)((long)&local_148 +
                                 (ulong)(byte)"abcdefghijklmnopqrstuvwxyz0123456789_"[lVar35]) =
                             (char)lVar35;
                        lVar35 = lVar35 + 1;
                      } while (lVar35 != 0x25);
                      iVar56 = memcmp(local_248,"tjctf{",6);
                      if ((iVar56 == 0) && (local_258[sVar26 + 0xf] == '}')) {
                        cVar19 = FUN_001022b0(uVar22,(int)sVar26 + -7);
                        if (cVar19 == '\0') {
                          for (uVar57 = 0; uVar57 < uVar55; uVar57 = uVar57 + 1) {
                            if (*(byte *)((long)&local_148 + (ulong)local_242[uVar57]) == 0xff)
                            goto LAB_00102175;
                            local_288[uVar57] =
                                 local_390[*(byte *)((long)&local_148 + (ulong)local_242[uVar57])];
                          }
                          uVar57 = 0;
                          uVar23 = FUN_001022c0(&local_2a8,0x20);
                          do {
                            uVar53 = 0;
                            uVar28 = (ulong)((uint)(((int)uVar57 + -1) * (int)uVar57) >> 1);
                            bVar29 = local_288[local_36b[uVar57]];
                            local_268[uVar57] = bVar29;
                            uVar37 = (uint)(*(byte *)(lVar38 + uVar57) % 0x25);
                            uVar36 = (uint)(*(byte *)(lVar50 + uVar57) % 0x25);
                            uVar21 = (uint)(*(byte *)(lVar1 + uVar57) % 0x25);
                            while( true ) {
                              cVar19 = FUN_001022b0(uVar53 & 0xffff,uVar57 & 0xffffffff);
                              if (cVar19 == '\0') break;
                              bVar10 = local_268[uVar53 & 0xffff];
                              uVar33 = (ulong)(uVar53 + (int)uVar28 & 0xffff);
                              iVar56 = extraout_EDX + (uint)bVar10;
                              uVar53 = uVar53 + 1;
                              uVar37 = (int)(((uint)*(byte *)(lVar5 + uVar33) * (uint)bVar10) % 0x25
                                            + uVar37) % 0x25;
                              uVar36 = (int)(((((uint)bVar10 * (uint)bVar10) % 0x25) *
                                             (uint)*(byte *)(lVar6 + uVar33)) % 0x25 + uVar36) %
                                       0x25;
                              uVar21 = (int)((int)((iVar56 + (iVar56 / 0x25 + (iVar56 >> 0x1f)) *
                                                             -0x25) *
                                                  (uint)*(byte *)(lVar34 + uVar33)) % 0x25 + uVar21)
                                       % 0x25;
                            }
                            bVar29 = bVar29 % 0x25;
                            uVar37 = (bVar29 + uVar37) % 0x25;
                            uVar36 = ((*(byte *)(lVar2 + uVar57) % 0x25) * uVar37 +
                                     (uint)bVar29 * (uint)bVar29 + uVar36) % 0x25;
                            *(short *)(local_428 + uVar57 * 2) =
                                 (short)((ulong)(uVar37 * 0x11 + (uint)*(byte *)(lVar4 + uVar57) +
                                                 ((uVar37 * uVar37) % 0x25) * 0x47 + uVar36 * 0x1f +
                                                 ((bVar29 * uVar36) % 0x25) * 0x3b +
                                                ((*(byte *)(lVar3 + uVar57) % 0x25 + uVar21 +
                                                 uVar37 * uVar36) % 0x25) * 0x2b) % 0xfb);
                            uVar57 = uVar57 + 1;
                          } while ((ushort)uVar57 < uVar14);
                          lVar50 = 0;
                          lVar38 = 0;
                          do {
                            uVar36 = (uint)*(byte *)(lVar8 + lVar38);
                            uVar57 = 0;
                            do {
                              pbVar44 = (byte *)(lVar7 + lVar50 + uVar57);
                              lVar1 = uVar57 * 2;
                              uVar57 = uVar57 + 1;
                              uVar36 = uVar36 + (uint)*pbVar44 *
                                                (uint)*(ushort *)(local_428 + lVar1);
                            } while (uVar55 != uVar57);
                            lVar50 = lVar50 + uVar55;
                            *(short *)(local_3e8 + lVar38 * 2) = (short)((ulong)uVar36 % 0xfb);
                            lVar38 = lVar38 + 1;
                          } while ((ushort)lVar38 < uVar14);
                          lVar38 = -0x61c8864680b583eb;
                          uVar57 = (ulong)uVar23 ^ 0x243f6a8885a308d3;
                          uVar23 = FUN_001022c0(local_248);
                          uVar28 = sVar26 << 0x20 ^ (ulong)uVar23 ^ 0x13198a2e03707344;
                          for (uVar33 = 0; sVar26 != uVar33; uVar33 = uVar33 + 1) {
                            uVar39 = uVar33 % uVar55;
                            uVar45 = (ulong)*(ushort *)(local_428 + uVar39 * 2) << 0x10 |
                                     (ulong)(byte)local_288[uVar39] |
                                     (ulong)(byte)local_268[(uVar33 * 3 + 1) % uVar55] << 8 |
                                     (ulong)*(byte *)(lVar9 + (uVar33 * 7 + 3) % uVar55) << 0x38 |
                                     (ulong)*(ushort *)(local_3e8 + ((uVar33 * 5 + 2) % uVar55) * 2)
                                     << 0x20;
                            uVar57 = ((ulong)*(byte *)(lVar40 + ((uVar28 & 0xffff) + uVar33 * 0x71)
                                                                % uVar46) ^
                                     (ulong)local_248[uVar33] << (sbyte)(((uint)uVar33 & 7) << 3) ^
                                     uVar57) + lVar38 + uVar45;
                            sVar30 = (local_248[uVar33] & 0x1f) + 1;
                            uVar57 = uVar57 << sVar30 | uVar57 >> 0x40 - sVar30;
                            uVar39 = ((ulong)*(byte *)(lVar8 + uVar39) << 0x28) + uVar45 + uVar57;
                            sVar30 = (byte)(uVar57 >> 0x3b) + 1;
                            uVar28 = ((ulong)*(byte *)(lVar7 + uVar33 % (uVar55 * uVar55)) << 0x18 ^
                                     0xd1b54a32d192ed03) +
                                     ((uVar39 << sVar30 | uVar39 >> 0x40 - sVar30) ^ uVar28);
                          }
                          lVar38 = 0;
                          do {
                            bVar29 = *(byte *)(lVar40 + ((ulong)(ushort)((ushort)uVar57 ^
                                                                        (ushort)uVar28) +
                                                        lVar38 * 0x11) % uVar46);
                            sVar30 = ((bVar29 ^ (byte)lVar38) & 0x1f) + 1;
                            bVar10 = *(byte *)(lVar7 + (lVar38 * 0x13 + 7U) % (uVar55 * uVar55));
                            uVar57 = ((ulong)*(byte *)(lVar5 + (lVar38 * 0x17 + 5U) %
                                                               (ulong)((uVar22 - 1) * uVar22 >> 1))
                                     << 0x20) + (ulong)CONCAT11(bVar10,bVar29) + lVar38 ^ uVar57;
                            uVar57 = uVar57 << sVar30 | uVar57 >> 0x40 - sVar30;
                            sVar30 = (byte)(uVar57 >> 0x3d) + 1;
                            uVar28 = (ulong)*(byte *)(lVar40 + (lVar38 + (ulong)bVar10) % uVar46) *
                                     0x10000 + uVar28 + 0x94d049bb133111eb + uVar57;
                            uVar28 = uVar28 << sVar30 | uVar28 >> 0x40 - sVar30;
                            lVar38 = lVar38 + 1;
                          } while (lVar38 != 0x1000);
                          if (uVar33 != 0) {
                            uVar22 = 0;
                            uVar46 = uVar27 ^ 0xdeadbeefcafebabe;
                            do {
                              bVar29 = *(byte *)(lVar40 + (ulong)(((uint)uVar46 & 0x3f) + uVar22 * 7
                                                                 ) % (ulong)uVar52);
                              bVar10 = local_248[(ulong)(((uint)uVar46 & 0xf) + uVar22) % uVar33];
                              bVar41 = bVar29 ^ bVar10;
                              bVar31 = (byte)uVar22;
                              bVar11 = bVar31 & 7;
                              uVar22 = uVar22 + 1;
                              uVar46 = (long)(int)((uint)(byte)(bVar10 << bVar11 |
                                                               bVar10 >> 8 - bVar11) + (uint)bVar29)
                                       ^ uVar46;
                              sVar30 = ((bVar41 ^ bVar31) & 0x1f) + 1;
                              uVar46 = (ulong)bVar41 + 0x9e3779b97f4a7c15 +
                                       (uVar46 << sVar30 | uVar46 >> 0x40 - sVar30);
                            } while (uVar52 != uVar22);
                            DAT_00105020 = uVar46 ^ DAT_00105020;
                          }
                          free(__ptr_00);
                          uVar24 = FUN_001022b0(uVar57 & 0xffffffff,uVar27 & 0xffffffff);
                          cVar19 = FUN_001022b0(uVar57 >> 0x20,uVar27 >> 0x20,uVar24);
                          if (extraout_DL == '\0' && cVar19 == '\0') {
                            uVar24 = FUN_001022b0(uVar28 & 0xffffffff,uVar54 & 0xffffffff);
                            cVar19 = FUN_001022b0(uVar28 >> 0x20,uVar54 >> 0x20,uVar24);
                            if (extraout_DL_00 == '\0' && cVar19 == '\0') {
                              puts("accepted");
                              uVar24 = 0;
                              goto LAB_00102191;
                            }
                          }
                          goto LAB_0010217d;
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
LAB_00102175:
      free(__ptr_00);
    }
LAB_0010217d:
    puts("rejected");
  }
  uVar24 = 1;
LAB_00102191:
  if (local_40 == *(long *)(in_FS_OFFSET + 0x28)) {
    return uVar24;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



// === FUNC 0x1021c0 (entry) ===

void processEntry entry(undefined8 param_1,undefined8 param_2)

{
  undefined auStack_8 [8];
  
  (*(code *)PTR___libc_start_main_00104fd8)
            (FUN_001011e0,param_2,&stack0x00000008,0,0,param_1,auStack_8);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}



// === FUNC 0x1021f0 (FUN_001021f0) ===

/* WARNING: Removing unreachable block (ram,0x00102203) */
/* WARNING: Removing unreachable block (ram,0x0010220f) */

void FUN_001021f0(void)

{
  return;
}



// === FUNC 0x102220 (FUN_00102220) ===

/* WARNING: Removing unreachable block (ram,0x00102244) */
/* WARNING: Removing unreachable block (ram,0x00102250) */

void FUN_00102220(void)

{
  return;
}



// === FUNC 0x102260 (_FINI_0) ===

void _FINI_0(void)

{
  if (DAT_00105018 == '\0') {
    if (PTR___cxa_finalize_00104ff8 != (undefined *)0x0) {
      FUN_00101100(PTR_LOOP_00105008);
    }
    FUN_001021f0();
    DAT_00105018 = 1;
    return;
  }
  return;
}



// === FUNC 0x1022b0 (FUN_001022b0) ===

bool FUN_001022b0(int param_1,int param_2)

{
  char in_AF;
  
  return ((((param_1 == param_2) << 6 | in_AF << 4) ^ 0x40U) & 0x40) != 0;
}



// === FUNC 0x1022c0 (FUN_001022c0) ===

ulong FUN_001022c0(long param_1,uint param_2)

{
  char cVar1;
  uint uVar2;
  ulong uVar3;
  ulong uVar4;
  long extraout_RDX;
  ulong uVar5;
  
  uVar5 = (ulong)param_2;
  uVar4 = 0;
  uVar3 = 0x6d2b79f5;
  while( true ) {
    cVar1 = FUN_001022b0(uVar4 & 0xffffffff,uVar5 & 0xffffffff,uVar4,uVar3);
    if (cVar1 == '\0') break;
    uVar4 = extraout_RDX + 1;
    uVar2 = ((int)extraout_RDX * 0x13 & 0xffU) + (uint)*(byte *)(param_1 + extraout_RDX) ^
            (uint)uVar3;
    uVar3 = (ulong)(uVar2 * -0x58a69800 | uVar2 * 0x27d4eb2d >> 0x15);
  }
  return uVar3 & 0xffffffff;
}



// === FUNC 0x102300 (FUN_00102300) ===

undefined8 FUN_00102300(undefined8 *param_1)

{
  return *param_1;
}



// === FUNC 0x102310 (FUN_00102310) ===

undefined8 FUN_00102310(char *param_1,undefined8 *param_2,size_t *param_3)

{
  int iVar1;
  FILE *__stream;
  size_t __size;
  void *__ptr;
  size_t sVar2;
  
  __stream = fopen(param_1,"rb");
  if (__stream != (FILE *)0x0) {
    iVar1 = fseek(__stream,0,2);
    if (iVar1 == 0) {
      __size = ftell(__stream);
      iVar1 = fseek(__stream,0,0);
      if (iVar1 == 0) {
        __ptr = malloc(__size);
        if (__ptr != (void *)0x0) {
          if (__size == 0) {
LAB_00102395:
            fclose(__stream);
            *param_2 = __ptr;
            *param_3 = __size;
            return 1;
          }
          sVar2 = fread(__ptr,1,__size,__stream);
          if (__size == sVar2) goto LAB_00102395;
          free(__ptr);
        }
      }
      fclose(__stream);
    }
    else {
      fclose(__stream);
    }
  }
  return 0;
}



// === FUNC 0x1023e0 (_DT_FINI) ===

void _DT_FINI(void)

{
  return;
}


