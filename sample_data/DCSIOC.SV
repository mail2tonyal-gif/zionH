DCSIOC.SV - DCS Safe I/O Connect Settings
/PROG DCSIOC
/ATTR
OWNER		= MNEDITOR;
COMMENT		= "DCS Safe IO Connect";
/MN
* Assignment[1]: ESTOP Chain
  Signal Name  = ESTOP_IN
  Input Type   = SPI
  Input Number = 1
  Output Type  = SPO
  Output Number = 1
  Logic        = DIRECT
  Comment      = Emergency stop input chain

* Assignment[2]: Safety Gate
  Signal Name  = GATE_MONITOR
  Input Type   = SPI
  Input Number = 2
  Output Type  = SPO
  Output Number = 2
  Logic        = DIRECT
  Comment      = Safety gate door monitor

* Assignment[3]: Reduced Speed Enable
  Signal Name  = SPEED_REDUCE
  Input Type   = DI
  Input Number = 101
  Output Type  = DO
  Output Number = 101
  Logic        = DIRECT
  Comment      = Operator presence - reduced speed trigger

* Assignment[4]: Zone 1 Active Output
  Signal Name  = ZONE1_ACTIVE
  Input Type   = INTERNAL
  Input Number = 1
  Output Type  = DO
  Output Number = 1
  Logic        = DIRECT
  Comment      = Zone 1 (WORK_ZONE_1) boundary output

* Assignment[5]: Zone 2 Active Output
  Signal Name  = ZONE2_ACTIVE
  Input Type   = INTERNAL
  Input Number = 2
  Output Type  = DO
  Output Number = 2
  Logic        = DIRECT
  Comment      = Zone 2 (FENCE_ZONE) boundary output
/END
