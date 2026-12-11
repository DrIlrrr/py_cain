import initial_param as p
import sys
import os
import shutil
from multiprocessing import Process
out_pwd=os.getcwd()
sys.path.append(out_pwd + '/CAIN_func/py_functions')


#import write_initial_cain
#import call_cain
# import create_list_of_dir
# import create_el_beam
# import main_block #as main_block


out_pwd=os.getcwd()+'/'+p.NAME_FOR_GENERAL_OUTPUT_DIR


import collect_data_in_one

p.NAME_FOR_OUTPUT_DIR='out_'
collect_data_in_one.collect_data_in_one()
working_dir_pwd=os.getcwd();
shutil.make_archive(working_dir_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ "/photons_beam", 'zip', working_dir_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ "/","photons_data.txt")
os.remove(working_dir_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/photons_data.txt')

import spectrum_plot
spectrum_plot.spectrum_plot()

import save_data_for_ML_in_aperture
save_data_for_ML_in_aperture.save_data_for_ML_in_aperture()