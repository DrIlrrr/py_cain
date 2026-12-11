#================================================================
# AUTHORS: I. Drebot
# main block
#================================================================

#IMPORTANT need add some new parameters in the list

def parameters_for_this_sim():

    import initial_param as p
    # import os
    # dir_for_safe = os.path.dirname(os.path.abspath(file_name))

    fp = open(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR + '/' + 'initial_for_this.txt', 'w')
    fp.write ("#================================================================\n")
    fp.write ("# AUTHORS: I. Drebot\n")
    fp.write ("# Initial parameters for CAIN\n")
    fp.write ("#================================================================\n")
    fp.write ("\n")
    n1=repr(p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR)
    fp.write ("NAME_FOR_OUTPUT_DIR=" + n1 + " \n")# % p.NAME_FOR_OUTPUT_DIR)
    fp.write ("\n")
    fp.write ("stat_increase=%10.0d\n" % p.stat_increase)
    fp.write ("\n")
    # fp.write ("###  Electrons beam parameteres\n")
    # fp.write ("n_macro=%10.0e           # Number of macroparticles\n" % p.n_macro)
    # fp.write ("chargebunch = %10.5e     # Charge per electrons bunch [c] pico->10^-12 femto->10^-15\n" % p.chargebunch)
    # fp.write ("energy_spread=%10.5e     # initial relative energy spread (not in [%%])\n" % p.energy_spread)
    # fp.write ("norm_emit_x=%10.5e       # Normilized emittance x [m rad]\n" % p.norm_emit_x)
    # fp.write ("norm_emit_y=%10.5e       # Normilized emittance x [m rad]\n" % p.norm_emit_y)
    # fp.write ("sigma_e_x=%10.5e         # horizontal electron beam size [m]\n" % p.sigma_e_x)
    # fp.write ("sigma_e_y=%10.5e         # vertical electron beam size [m]\n" % p.sigma_e_y)
    # fp.write ("bunch_length=%10.5e      # intial bunch length [m]\n" % p.bunch_length)
    fp.write ("\n")
    fp.write ("shifting_electrons_x = %10.5e   #\n" % p.shifting_electrons_x)
    fp.write ("shifting_electrons_y = %10.5e   #\n" % p.shifting_electrons_y)
    fp.write ("shifting_electrons_s = %10.5e   #\n" % p.shifting_electrons_s)
    fp.write ("shifting_electrons_t = %10.5e   #\n" % p.shifting_electrons_t)
    fp.write ("\n")
    fp.write ("\n")
    fp.write ("### LASER parameteres\n")
    fp.write ("angle_deg=%10.5e               # in degree\n" % p.angle_deg)
    fp.write ("pulseE=%10.5e                  # laser puse energy [J]\n" % p.pulseE)
    fp.write ("sigLrx=%10.5e                  # given in [mu m] micro meter like 2 weist w0=28\n" % p.sigLrx)
    fp.write ("sigLry=%10.5e                  # given in [mu m] micro meter like 2 weist w0=28\n" % p.sigLry)
    fp.write ("laserwl=%10.5e                 # laser wavelenth [nm] nano meters\n" % p.laserwl)
    fp.write ("sigt=%10.5e                    # pulse length [ps]\n" % p.sigt)
    fp.write ("shifting_laser_x = %10.5e  #\n" % p.shifting_laser_x)
    fp.write ("shifting_laser_y = %10.5e  #\n" % p.shifting_laser_y)
    fp.write ("shifting_laser_s = %10.5e  #\n" % p.shifting_laser_s)
    fp.write ("shifting_laser_t = %10.5e  #\n" % p.shifting_laser_t)
    fp.write ("\n")
    fp.write ("## colimator parameters\n")
    fp.write ("distance_to_colimator = %10.5e;    # distance from IP to colimator [m] \n" % p.distance_to_colimator)
    fp.write ("collimator_aperture = %10.5e;      # radius of callimator window [m]\n" % p.collimator_aperture)
    fp.write ("collimator_displasment_x = %10.5e;\n" % p.collimator_displasment_x)
    fp.write ("collimator_displasment_y = %10.5e;\n" % p.collimator_displasment_y)
    fp.write ("\n")
    fp.write ("#STOKES=[0 0 1] linear\n")
    fp.write ("STOKES_1= %10.5e\n" %  p.STOKES_1)
    fp.write ("STOKES_2= %10.5e\n" %  p.STOKES_2)
    fp.write ("STOKES_3= %10.5e\n" %  p.STOKES_3)
