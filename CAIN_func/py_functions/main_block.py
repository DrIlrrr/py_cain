#================================================================
# AUTHORS: I. Drebot
# main block
#================================================================


def main_block(*nii):
    # *ni means variable lenth of arguments *args
    
    import initial_param as p 
    import create_list_of_dir
    import create_el_beam    
    import parameters_for_this_sim
    import write_initial_cain    
    # import call_cain 
    # from multiprocessing import Process
    import subprocess
    import os
    import shutil
    import save_data_into_H5
    import save_electrons_data_into_H5
    import save_initial_electrons_data_into_H5
    import spectrum_plot
    import save_data_for_ML_in_aperture
    import save_data_for_ML_1
    import save_data_for_ML_2
    import save_data_for_ML_5
    import astra2cain


    # p.NAME_FOR_OUTPUT_DIR='out'
    # for ni in nii:
    #     p.NAME_FOR_OUTPUT_DIR += '_' + str(ni)


    create_list_of_dir.create_list_of_dir()

    # astra2cain.astra2cain(p.astra_beam_file)
    create_el_beam.create_el_beam()

    parameters_for_this_sim.parameters_for_this_sim()

    # #run CAIN using 5 paralel process
    working_dir_pwd=os.getcwd();
    cain_home_dir=working_dir_pwd + "/CAIN_func/"
    cain_tmp=working_dir_pwd + '/' + p.NAME_FOR_GENERAL_OUTPUT_DIR +'/'+ p.NAME_FOR_OUTPUT_DIR + '/cain_tmp/'
    
    print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
    # print('cain_tmp = ' + cain_tmp)
    # print('cain_home_dir = ' + cain_home_dir)
    print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')

    nii=1
    while nii<p.stat_increase+1:
        write_initial_cain.write_initial_cain(nii)
        nii+=1



    if p.stat_increase<5:
        for ni in range(1,p.stat_increase+1):  
            myinput = open(cain_tmp+'initial_' + str(ni) + '.i')
            myoutput = open(cain_tmp+'cain_out_' + str(ni) + '.txt', 'w')
            result = subprocess.Popen([cain_home_dir + 'cain_compiled.mac'], stdin=myinput, stdout=myoutput,cwd=cain_tmp)
            result.wait()
    else:
        ni=1
        while ni<p.stat_increase:  

            myinput_1 = open(cain_tmp+'initial_' + str(ni) + '.i')
            myoutput_1 = open(cain_tmp+'cain_out_' + str(ni) + '.txt', 'w')
            result_1 = subprocess.Popen([cain_home_dir + 'cain_compiled.mac'], stdin=myinput_1, stdout=myoutput_1,cwd=cain_tmp)
            
            myinput_2 = open(cain_tmp+'initial_' + str(ni+1) + '.i')
            myoutput_2 = open(cain_tmp+'cain_out_' + str(ni+1) + '.txt', 'w')
            result_2 = subprocess.Popen([cain_home_dir + 'cain_compiled.mac'], stdin=myinput_2, stdout=myoutput_2,cwd=cain_tmp)

            myinput_3 = open(cain_tmp+'initial_' + str(ni+2) + '.i')
            myoutput_3 = open(cain_tmp+'cain_out_' + str(ni+2) + '.txt', 'w')
            result_3 = subprocess.Popen([cain_home_dir + 'cain_compiled.mac'], stdin=myinput_3, stdout=myoutput_3,cwd=cain_tmp)

            myinput_4 = open(cain_tmp+'initial_' + str(ni+3) + '.i')
            myoutput_4 = open(cain_tmp+'cain_out_' + str(ni+3) + '.txt', 'w')
            result_4 = subprocess.Popen([cain_home_dir + 'cain_compiled.mac'], stdin=myinput_4, stdout=myoutput_4,cwd=cain_tmp)

            myinput_5 = open(cain_tmp+'initial_' + str(ni+4) + '.i')
            myoutput_5 = open(cain_tmp+'cain_out_' + str(ni+4) + '.txt', 'w')
            result_5 = subprocess.Popen([cain_home_dir + 'cain_compiled.mac'], stdin=myinput_5, stdout=myoutput_5,cwd=cain_tmp)

            result_1.wait()
            result_2.wait()
            result_3.wait()
            result_4.wait()
            result_5.wait()

            print('++++++++++++++++++++++++++++++LOOP ' + str(ni+4) + '+++++FROM '  + str(p.stat_increase) +   '+++++++++++++++++++++')
        
            ni+=5


    # delete temp files
    for nii in range(2,p.stat_increase-1,1):
        os.remove(cain_tmp + 'initial_' + str(nii) + '.i')
        os.remove(cain_tmp + 'cain_out_' + str(nii) + '.txt')


    #Save photons data into H5 file
    save_data_into_H5.save_data_into_H5()

    # Save electronns data into H5 file after collision
    if p.save_el_data==1:
        save_electrons_data_into_H5.save_electrons_data_into_H5()

    # save_initial_electrons_data_into_H5
    save_initial_electrons_data_into_H5.save_initial_electrons_data_into_H5()


    print('++++++++++++++++++++++++++++++DATA++++SAVED+++++++++++++++++++++++++')
    
    spectrum_plot.spectrum_plot()
    print('++++++++++++++++++++++++++++++PLOTS++++DONE+++++++++++++++++++++++++')
    
    # save_data_for_ML_in_aperture.save_data_for_ML_in_aperture()
    
    # save_data_for_ML_1.save_data_for_ML_1()   
    # save_data_for_ML_2.save_data_for_ML_2()   
    # save_data_for_ML_5.save_data_for_ML_5()



    # shutil.make_archive(working_dir_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ "/photons_beam", 'zip', working_dir_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ "/","photons_data.txt")
    # os.remove(working_dir_pwd + "/" + p.NAME_FOR_GENERAL_OUTPUT_DIR+'/'+ p.NAME_FOR_OUTPUT_DIR+ '/photons_data.txt')
