#================================================================
# AUTHORS: I. Drebot
# Shell for cain
#================================================================
#import os
#os.chdir('CAIN_func')


import initial_param as p
import sys
import os
out_pwd=os.getcwd()
sys.path.append(out_pwd + '/CAIN_func/py_functions')

for pni in range(1,3000):
    p.norm_emit_x=(pni/1000)*1e-6;
    p.norm_emit_y=(pni/1000)*1e-6;

    # for pnii in range(1,2):
    #     p.sigma_e_x=pnii*10*1e-6;
    #     p.sigma_e_y=pnii*10*1e-6;

    p.NAME_FOR_OUTPUT_DIR='out_'+str(pni)+'_'+str(0);
    # create_list_of_dir.create_list_of_dir()
    # create_el_beam.create_el_beam()
    # import parameters_for_this_sim
    # parameters_for_this_sim.parameters_for_this_sim()

    for ni in range(1,p.stat_increase+1):

        # write_initial_cain.write_initial_cain(ni)
        #
        # call_cain.call_cain()


    # import collect_data_in_one
    # collect_data_in_one.collect_data_in_one()
    #
    # import spectrum_plot
    # spectrum_plot.spectrum_plot()

        import save_data_for_ML
        save_data_for_ML.save_data_for_ML()



# for pni in range(1,4):
#     p.norm_emit_x=pni*1e-6;
#     p.norm_emit_y=pni*1e-6;
#
#     for pnii in range(1,4):
#         p.sigma_e_x=pnii*10*1e-6;
#         p.sigma_e_y=pnii*10*1e-6;
#
#         p.NAME_FOR_OUTPUT_DIR='out_'+str(pni)+'_'+str(pnii);
#
#
#
#         # import spectrum_plot
#         # spectrum_plot.spectrum_plot()
#
#         import save_data_for_ML
#         save_data_for_ML.save_data_for_ML()


os.popen('find . | grep -E "(__pycache__|\.pyc|\.pyo$)" | xargs rm -rf')
