DCSPOS.SV - DCS Position Check Settings
/PROG DCSPOS
/ATTR
OWNER		= MNEDITOR;
COMMENT		= "DCS Position Check Config";
PROG_SIZE	= 0;
/MN
Zone[1]:
  Zone Name    = WORK_ZONE_1
  Enable       = TRUE
  Stop Type    = STOP1
  Check Type   = CARTESIAN
  X_Min        = -800.0
  X_Max        =  800.0
  Y_Min        = -600.0
  Y_Max        =  600.0
  Z_Min        =    0.0
  Z_Max        = 1500.0
  Output Signal = DO[1]
  Comment      = Primary work envelope

Zone[2]:
  Zone Name    = FENCE_ZONE
  Enable       = TRUE
  Stop Type    = STOP0
  Check Type   = CARTESIAN
  X_Min        = -1200.0
  X_Max        =  1200.0
  Y_Min        = -1200.0
  Y_Max        =  1200.0
  Z_Min        = -200.0
  Z_Max        = 2000.0
  Output Signal = DO[2]
  Comment      = Safety fence perimeter

Zone[3]:
  Zone Name    = SINGULARITY_AVOID
  Enable       = TRUE
  Stop Type    = STOP1
  Check Type   = JOINT
  J1_Min       = -170.0
  J1_Max       =  170.0
  J2_Min       =  -90.0
  J2_Max       =   80.0
  J3_Min       =  -75.0
  J3_Max       =  255.0
  J4_Min       = -190.0
  J4_Max       =  190.0
  J5_Min       = -125.0
  J5_Max       =  125.0
  J6_Min       = -360.0
  J6_Max       =  360.0
  Output Signal = DO[3]
  Comment      = Joint envelope with safety margins
/END
