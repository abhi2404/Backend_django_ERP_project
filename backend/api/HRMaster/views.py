from curses.ascii import EM
from operator import ge
from unicodedata import category
from django.db.models import CharField
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from uritemplate import partial
from HRMaster.models.models import *
from api.HRMaster.serializer import *
from user_app.models.users import User
from datetime import date
from backend.settings import VIEW_IMAGE
from django.db.models import F 
from django.db.models.functions import Cast
from api.rolesright.serializer import *
from rolesrights.models import *

# HR mainDropdown


class HRmainDropDown(APIView):

    # Filter data for parent none && status DELETE
    def get_queryset(self, mustr_data):
        return mustr_data.filter(parent=None).exclude(status='DELETE')

    # View For Mustroll main Dropdown
    def get(self, request):
        mustr_dropdown = HRMasterDropdown.objects.all()
        drop_data = self.get_queryset(mustr_dropdown)
        srlz_data = HRMainDropSerializer(drop_data, many=True)
        return Response(srlz_data.data, status=status.HTTP_200_OK)


# HR main dropdown operations i.e get, put, delete, post
class HRmainDropdownOperations(APIView):

    # Get data filtered by primary key

    def get(self, request, pk):
        try:
            data = HRMasterDropdown.objects.get(id=pk)
        except HRMasterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        srlz = HRDropOperationsSerializer(data)
        return Response(srlz.data, status=status.HTTP_200_OK)

    # Add child Categories using parent primary key

    def post(self, request, pk):
        max_level = HRMasterDropdown.objects.filter(
            id=request.data['parent']).values('max_level')  # get max_level of parent
        same_data = HRMasterDropdown.objects.filter(
            parent=request.data['parent'], label=request.data['title'])  # get inserted data if exist
        if len(same_data) != 0:
            return Response({'error': 'Label already exist!'}, status=status.HTTP_409_CONFLICT)
        request.data['max_level'] = max_level[0]['max_level']-1
        srlz = HRDropOperationsSerializer(data=request.data)
        if srlz.is_valid():
            srlz.save()
            return Response(srlz.data, status=status.HTTP_201_CREATED)
        else:
            return Response(srlz.errors, status=status.HTTP_404_NOT_FOUND)

    # update data using primary key

    def put(self, request, pk):
        try:
            drop_data = HRMasterDropdown.objects.get(pk=pk)
        except HRMasterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        check_same_entry = HRMasterDropdown.objects.filter(
            parent=request.data['parent'], label=request.data['title'])
        if len(check_same_entry) != 0:
            return Response({'error': 'Label already exist'}, status=status.HTTP_409_CONFLICT)
        srlz = HRDropOperationsSerializer(drop_data, request.data)
        if srlz.is_valid():
            srlz.save()
            return Response(srlz.data, status=status.HTTP_201_CREATED)
        else:
            return Response(srlz.errors, status=status.HTTP_400_BAD_REQUEST)

    # delete data using primary key

    def delete(self, request, pk):
        try:
            drop_data = HRMasterDropdown.objects.get(pk=pk)
        except HRMasterDropdown.DoesNotExist:
            return Response({'error': 'label not found'}, status=status.HTTP_404_NOT_FOUND)
        drop_data.delete()
        return Response({"msg": "Successfully Deleted"}, status=status.HTTP_204_NO_CONTENT)


class EmployeeDropdownView(APIView):

    def get_queryset(self, mustr_data, dept, category, childCategory, grandchildCategory):
        child_category_label = HRMasterDropdown.objects.filter(
            id=childCategory).values('label')[0]['label']
        if(child_category_label == 'DESIGNATION'):
            data = mustr_data.filter(dept=dept, join_desgn=grandchildCategory)
        elif(child_category_label == 'LADDER'):
            data = mustr_data.filter(dept=dept, ladder=grandchildCategory)
        elif(child_category_label == 'CADRE'):
            data = mustr_data.filter(dept=dept, cadre=grandchildCategory)
        return data

    def get(self, request):
        dept = request.query_params['dept']
        category = request.query_params['category']
        childCategory = request.query_params['childCategory']
        grandchildCategory = request.query_params['grandchildCategory']
        queryset = EmployeePrimDetail.objects.all()
        drop_data = self.get_queryset(
            queryset, dept, category, childCategory, grandchildCategory)

        srlz = EmployeeDropdown(drop_data, many=True)
        return Response(srlz.data, status=status.HTTP_200_OK)


class AddEmployee(APIView):
    def get(self, request):
        from django.http import JsonResponse
        pk = request.GET['user']
        data = {}

        # fetch all data corresponding to user

        user = User.objects.get(id=pk)
        prim = EmployeePrimDetail.objects.get(user=user)
        per = EmployeePerDetail.objects.get(user=prim)
        add = EmployeeAddress.objects.get(user=prim)

        # customize primary data

        primary = {}
        primary["organization"] = [str(prim.child_org.parent.id), str(
            prim.child_org.id), str(prim.dept.id)]
        primary["typeOfEmployment"] = self.list_with_parent(
            prim.emp_type.id, HRMasterDropdown)
        primary["categoryOfEmployee"] = str(prim.emp_category.id)
        primary["cadreOfEmployee"] = str(prim.cadre.id)
        primary["ladderOfEmployee"] = str(prim.ladder.id)
        primary["workingShift"] = self.list_with_parent(
            prim.shift.id, HRMasterDropdown)

        # Add primary to data

        data["primary"] = primary

        # customize basic data

        basic = {}
        basic["empCode"] = prim.empCode
        basic["title"] = str(prim.title.id)
        basic["name"] = prim.name
        basic["dateOfJoining"] = datetime.strptime(
            str(prim.DateOfJoin)+"T0-00-01-001Z", "%Y-%m-%dT%H-%M-%S-%f%z")
        basic["currentDesignation"] = self.list_with_parent(
            prim.current_desg.id, HRMasterDropdown)
        basic["onboardDesignation"] = self.list_with_parent(
            prim.join_desgn.id, HRMasterDropdown)
        try:
            basic['departmentalRights']=list(AssignRole.objects.filter(roles_type__label='Departmental',user=prim).values_list('roles',flat=True))[0]
        except:
            basic['departmentalRights']=[]
        try:
            basic['institutionalRights']=list(AssignRole.objects.filter(roles_type__label='Institutional',user=prim).values_list('roles',flat=True))[0]
        except:
            basic['institutionalRights']=[]
        basic["reportingLevels"] = self.get_list_reporting(prim, reporting)
        basic["appraisalLevels"] = self.get_list_reporting(prim, AarReporting)
        basic["separationLevels"] = self.get_list_reporting(
            prim, SeperationReporting)

        # Add basic to data

        data["basic"] = basic

        # customize personal data

        personal = {}

        try:
            personal["personalImagePath"] = VIEW_IMAGE+user.profile_img
        except:
            personal["personalImagePath"] = None
        personal["fname"] = per.Fname
        personal["mname"] = per.Mname
        personal["dob"] = datetime.strptime(
            str(per.dob)+"T0-00-01-001Z", "%Y-%m-%dT%H-%M-%S-%f%z")
        personal["age"] = self.age(per.dob)
        personal["bloodGroup"] = str(per.bloodGroup.id)
        personal["gender"] = str(per.gender.id)
        personal["nationality"] = str(per.nationality.id)
        personal["caste"] = str(per.caste.id)
        personal["marital"] = str(per.maratial_status.id)
        personal["religion"] = str(per.religion.id)
        personal["panNo"] = per.pan_no
        personal["AadharNo"] = per.aadhar_number
        personal["mobileNo"] = prim.mob
        personal["altMobileNo"] = prim.alt_mob
        personal["email"] = prim.email
        personal["pArea"] = add.p_area
        personal["pDistrict"] = add.p_district
        personal["pState"] = add.p_state
        personal["pZipCode"] = add.p_pincode
        personal["sameAsPermanentAddress"] = add.sameAsp
        personal["cArea"] = add.c_area
        personal["cDistrict"] = add.c_district
        personal["cState"] = add.c_state
        personal["cZipCode"] = add.c_pincode

        # Add personal to data

        data["personal"] = personal

        # Add qualification to data

        data["qualification"] = self.getEmpAcademics(prim)

        # Add experience to data

        data["experience"] = self.getExp(prim)

        # customize docs data

        docs = {}
        try:
            docs["characterUploadDocument"] = VIEW_IMAGE+user.character_certi
            docs["experienceUploadDocument"] = VIEW_IMAGE+user.exp_certi
            docs["medicalUploadDocument"] = VIEW_IMAGE+user.medical_certi
        except:
            docs["characterUploadDocument"] = user.character_certi
            docs["experienceUploadDocument"] = user.exp_certi
            docs["medicalUploadDocument"] = user.medical_certi
        data["uploadDocs"] = docs
        res = {}
        res["reportingLevels"] = list(reporting.objects.filter(user=prim).values(
            label=F('reporting_to__name'), value=F('reporting_to')).order_by('rep_no'))
        res["appraisalLevels"] = list(AarReporting.objects.filter(user=prim).values(
            label=F('reporting_to__name'), value=F('reporting_to')).order_by('rep_no'))
        res["separationLevels"] = list(SeperationReporting.objects.filter(user=prim).values(
            label=F('reporting_to__name'), value=F('reporting_to')).order_by('rep_no'))
        data["level"] = res
        return JsonResponse(data, status=status.HTTP_200_OK, safe=False)

    def list_with_parent(self, child, table):
        data = []
        while(True):
            details = table.objects.get(id=child)
            data.append(str(details.id))
            if(details.parent.parent == None):
                break
            child = details.parent.id
        return data[::-1]

    # fetch reporting from database

    def get_list_reporting(self, prim, table):
        rep = []
        rep_data = table.objects.filter(user=prim).values('cat_emp', 'child_org', 'dept', 'reporting_to', 'child_org__parent',
                                                          'reporting_to__emp_category', 'reporting_to__current_desg', 'reporting_to__current_desg__parent','sno')
        for r in rep_data:
            data = {}
            data['sno']=r['sno']
            data['organization'] = [str(r['child_org__parent']), str(
                r['child_org']), str(r['dept'])]
            data['categoryOfEmployee'] = [str(r['reporting_to__emp_category']), str(
                r['reporting_to__current_desg__parent']), str(r['reporting_to__current_desg'])]
            data['nameOfEmployee'] = r['reporting_to']
            rep.append(data)
        return rep

    def age(self, born):
        today = date.today()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))

    # fetch Employee Academics details from database

    def getEmpAcademics(self, prim):
        res=[]
        predefinedTypes = ['High','Senior','Diploma','UG','PG','PHd']
        academics = EmployeeAcademics.objects.filter(user=prim).annotate(univ=Cast('univ_name',output_field=CharField())).values('id','pass_year','marks_type','cgpa_or_percent','board','area_spl','univ_name','mode_of_degree','degree_status','marksheet','univ')
        not_other=academics.filter(marks_type__in=predefinedTypes)
        for acad in not_other:
            data={}
            data['id']=acad['id']
            data['pass_year']=acad['pass_year']
            data['marks_type']=acad['marks_type']
            data['cgpa_or_percent']=acad['cgpa_or_percent']
            if acad['board']!=None:
                data['board']=acad['board']
            data['area_spl']=acad['area_spl']
            if acad['univ_name']!=None:
                data['univ_name']=acad['univ']
            if acad['degree_status']!=None:
                data['degree_status']=str(acad['degree_status'])
            data['marksheet']=VIEW_IMAGE+acad['marksheet']
            res.append(data)

        other=academics.exclude(marks_type__in=predefinedTypes)

        for acad in other:
            data={}
            data['id']=acad['id']
            data['pass_year']=acad['pass_year']
            data['marks_type']='Other'
            data['other']=acad['marks_type']
            data['cgpa_or_percent']=acad['cgpa_or_percent']
            if acad['board']!=None:
                data['board']=acad['board']
            data['area_spl']=acad['area_spl']
            if acad['univ_name']!=None:
                data['univ_name']=acad['univ']
            if acad['degree_status']!=None:
                data['degree_status']=str(acad['degree_status'])
            data['marksheet']=VIEW_IMAGE+acad['marksheet']
            res.append(data)
        return {'qualificationLevels':res}

    def getExp(self,prim):
        CurExp=[]
        PrevExp=[]
        exp=EmployeeExperience.objects.filter(user=prim)
        current_exp=exp.filter(exp_type='current').values()
        prev_exp=exp.exclude(exp_type='current').values()
        
        for current in current_exp:
            data={}
            data['id']=current['id']
            data["typeOfExperience"]=current['exp_type']
            data["toFrom"]=[datetime.strptime(
            str(current['fdate'])+"T0-00-01-001Z", "%Y-%m-%dT%H-%M-%S-%f%z"),datetime.strptime(
            str(current['Tdate'])+"T0-00-01-001Z", "%Y-%m-%dT%H-%M-%S-%f%z")]
            data["actual_years"]=current['actual_years']
            data["actual_months"]=current['actual_months']
            data["eff_years"]=current['eff_years']
            data["eff_months"]=current['eff_months']
            data["org"]=current['org']
            data["desgn"]=current['desgn']
            data["agp"]=str(current['agp'])
            data["gross_sal"]=current['gross_sal']
            data["remark"]=current['remark']
            CurExp.append(data)

        for current in prev_exp:
            data={}
            data['id']=current['id']
            data["typeOfExperience"]=current['exp_type']
            data["toFrom"]=[datetime.strptime(
            str(current['fdate'])+"T0-00-01-001Z", "%Y-%m-%dT%H-%M-%S-%f%z"),datetime.strptime(
            str(current['Tdate'])+"T0-00-01-001Z", "%Y-%m-%dT%H-%M-%S-%f%z")]
            data["actual_years"]=current['actual_years']
            data["actual_months"]=current['actual_months']
            data["eff_years"]=current['eff_years']
            data["eff_months"]=current['eff_months']
            data["org"]=current['org']
            data["desgn"]=current['desgn']
            data["agp"]=str(current['agp'])
            data["gross_sal"]=current['gross_sal']
            data["remark"]=current['remark']
            PrevExp.append(data)

        return {'previousExperience':PrevExp,'currentExperience':CurExp}
    # post request for add employee

    def post(self, request):

        # primary data
        prim = request.data['prim']
        ur= request.data['user']
        # customize prim data
        user = {}
        user["password"] = "ERP@123"
        user["username"] = prim['email']
        user["first_name"] = prim['name']
        user["last_name"] = ""
        user["email"] = prim['email']
        user['profile_img']=ur['profile_img']
        user['character_certi']=ur['character_certi']
        user['medical_certi']=ur['medical_certi']
        user['exp_certi']=ur['exp_certi'] 

        # save employee data
        user_srlz = UserSerializer(data=user)
        if user_srlz.is_valid():
            user_srlz.save()

        else:
            return Response({'error': user_srlz.errors}, status=status.HTTP_400_BAD_REQUEST)
        # save employee prim details

        user_id = get_object_or_404(User, id=user_srlz.data['id'])
        prim_srlz = EmployeePrimDetailSerializer(data=request.data['prim'])
        if prim_srlz.is_valid():
            prim_srlz.save(user=user_id)
        else:
            User.objects.get(id=user_id).delete()
            return Response(prim_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # save employee per details

        prim_user = get_object_or_404(
            EmployeePrimDetail, user=prim_srlz.data['user'])
        per_srlz = EmployeePerDetailSerializer(data=request.data['per'])
        if per_srlz.is_valid():
            per_srlz.save(user=prim_user)
        else:
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(per_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # save roles
        inst_right=masterDropdown.objects.filter(label='Institutional')
        dept_right=masterDropdown.objects.filter(label='Departmental')
        request.data['deptRights']['user']=prim_user
        request.data['deptRights']['roles_type']=dept_right.get().pk
        roles_srlz=assignRolesSerilizer(data=request.data['deptRights'])
        if roles_srlz.is_valid():
            roles_srlz.save(roles_type=dept_right.get())
        else:
            EmployeePerDetail.objects.get(user=prim_user).delete()
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(roles_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        if len(request.data['insRights'])>0:
            ins_srlz=assignRolesSerilizer(data=request.data['insRights'])
            request.data['insRights']['user']=prim_user
            request.data['insRights']['roles_type']=inst_right.get().pk
            if ins_srlz.is_valid():
                ins_srlz.save(roles_type=inst_right.get())
            else:
                AssignRole.objects.filter(role_type=dept_right['id'],user=prim_user).delete()
                EmployeePerDetail.objects.get(user=prim_user).delete()
                EmployeePrimDetail.objects.get(user=prim_user).delete()
                User.objects.get(id=user_id).delete()
                return Response(roles_srlz.errors, status=status.HTTP_400_BAD_REQUEST)
        # save employee Address

        add_srlz = EmployeeAddressSerializer(data=request.data['address'])
        if add_srlz.is_valid():
            add_srlz.save(user=prim_user)
        else:
            AssignRole.objects.get(user=prim).delete()
            EmployeePerDetail.objects.get(user=prim_user).delete()
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(add_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # save employee Academics details

        acad_srlz = EmployeeAcademicsSerializer(
            data=request.data['academics'], many=True)
        if acad_srlz.is_valid():
            acad_srlz.save(user=prim_user)
        else:
            AssignRole.objects.get(user=prim).delete()
            EmployeeAddress.objects.get(user=prim_user).delete()
            EmployeePerDetail.objects.get(user=prim_user).delete()
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(acad_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # save employee Experience if have

        if (request.data['exp']):
            exp_srlz = EmployeeExperienceSerializer(
                data=request.data['exp'], many=True)
            if exp_srlz.is_valid():
                exp_srlz.save(user=prim_user, added_by=prim_user)
            else:
                AssignRole.objects.get(user=prim).delete()
                EmployeeAcademics.objects.filter(user=prim_user).delete()
                EmployeeAddress.objects.get(user=prim_user).delete()
                EmployeePerDetail.objects.get(user=prim_user).delete()
                EmployeePrimDetail.objects.get(user=prim_user).delete()
                User.objects.get(id=user_id).delete()
                return Response(exp_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # save employee Reporing

        reporting_srlz = reportingSerializer(
            data=request.data['reporting'], many=True)
        if reporting_srlz.is_valid():
            reporting_srlz.save(user=prim_user)
        else:
            if (request.data['exp']):
                EmployeeExperience.objects.filter(user=prim_user).delete()
            AssignRole.objects.get(user=prim).delete()
            EmployeeAcademics.objects.filter(user=prim_user).delete()
            EmployeeAddress.objects.get(user=prim_user).delete()
            EmployeePerDetail.objects.get(user=prim_user).delete()
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(reporting_srlz.errors, status=status.HTTP_400_BAD_REQUEST)
        # save employee AAR Reporing

        aar_srlz = AarReportingSerializer(
            data=request.data['aar'], many=True)
        if aar_srlz.is_valid():
            aar_srlz.save(user=prim_user)
        else:
            reporting.objects.filter(user=prim_user).delete()
            if (request.data['exp']):
                EmployeeExperience.objects.filter(user=prim_user).delete()
            AssignRole.objects.get(user=prim).delete()
            EmployeeAcademics.objects.filter(user=prim_user).delete()
            EmployeeAddress.objects.get(user=prim_user).delete()
            EmployeePerDetail.objects.get(user=prim_user).delete()
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(aar_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # save employee Sepration Reporing

        sep_srlz = SeperationReportingSerializer(
            data=request.data['sep'], many=True)
        if sep_srlz.is_valid():
            sep_srlz.save(user=prim_user)
            return Response({'msg': 'Employee successfully created'}, status=status.HTTP_200_OK)
        else:
            AarReporting.objects.filter(user=prim_user).delete()
            reporting.objects.filter(user=prim_user).delete()
            if (request.data['exp']):
                EmployeeExperience.objects.filter(user=prim_user).delete()
            AssignRole.objects.get(user=prim).delete()
            EmployeeAcademics.objects.filter(user=prim_user).delete()
            EmployeeAddress.objects.get(user=prim_user).delete()
            EmployeePerDetail.objects.get(user=prim_user).delete()
            EmployeePrimDetail.objects.get(user=prim_user).delete()
            User.objects.get(id=user_id).delete()
            return Response(sep_srlz.errors, status=status.HTTP_400_BAD_REQUEST)


    def put(self, request):

        # primary data
        prim = request.data['prim']
        ur= request.data['user']
        # customize prim data
        user = {}
        user["first_name"] = prim['name']
        user["last_name"] = ""
        user["email"] = prim['email']
        user['username']=prim['email']
        user['profile_img']=ur['profile_img']
        user['character_certi']=ur['character_certi']
        user['medical_certi']=ur['medical_certi']
        user['exp_certi']=ur['exp_certi'] 

        # get employee data
        data=User.objects.get(username=prim['email'])
        user_srlz = UserSerializer(data,user,partial=True)
        if user_srlz.is_valid():
            user_srlz.save()
        else:
            return Response({'error': user_srlz.errors}, status=status.HTTP_400_BAD_REQUEST)
        # update employee prim details

        user_id = get_object_or_404(User, id=user_srlz.data['id'])
        prim_data=EmployeePrimDetail.objects.get(pk=user_id)
        prim_srlz = EmployeePrimDetailSerializer(prim_data,request.data['prim'])
        if prim_srlz.is_valid():
            prim_srlz.save(user=user_id)
        else:
            return Response(prim_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # update employee per details

        per_user = EmployeePerDetail.objects.get(pk=prim_data)
        per_srlz = EmployeePerDetailSerializer(per_user,request.data['per'])
        if per_srlz.is_valid():
            per_srlz.save(user=prim_data)
        else:
            return Response(per_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        #update roles
        inst_rights=AssignRole.objects.filter(roles_type__label='Institutional',user=prim_data)
        dept_rights=AssignRole.objects.filter(roles_type__label='Departmental',user=prim_data)
        if(dept_rights):
            dept_srlz=assignRolesSerilizer(dept_rights.get(),request.data['deptRights'],partial=True)
            if dept_srlz.is_valid():
                dept_srlz.save()
        if(inst_rights):
            inst_srlz=assignRolesSerilizer(inst_rights.get(),request.data['insRights'],partial=True)
            if inst_srlz.is_valid():
                inst_srlz.save()
        else:
            request.data['insRights']['user']=prim_data
            request.data['insRights']['roles_type']=masterDropdown.objects.filter(label='Institutional').get().pk
            print(request.data['insRights'])
            inst_srlz=assignRolesSerilizer(data=request.data['insRights'])
            if inst_srlz.is_valid():
                inst_srlz.save()
        # update employee Address
        add=EmployeeAddress.objects.get(pk=prim_data)
        add_srlz = EmployeeAddressSerializer(add,request.data['address'])
        if add_srlz.is_valid():
            add_srlz.save(user=prim_data)
        else:
            return Response(add_srlz.errors, status=status.HTTP_400_BAD_REQUEST)

        # update employee Academics details
        academics=request.data['academics']
        instances=[]
        new_instances=[]
        for acad in academics:
            try:
                obj=get_object_or_404(EmployeeAcademics,pk=acad['id'])
                obj_srlz=EmployeeAcademicsSerializer(obj,acad)
                if obj_srlz.is_valid():
                    obj_srlz.save()
                    instances.append(acad['id'])
            except:
                new_instances.append(acad)
        EmployeeAcademics.objects.filter(user=prim_data).exclude(id__in=instances).delete()  
        acad_srlz = EmployeeAcademicsSerializer(data=new_instances, many=True)
        if acad_srlz.is_valid():
            acad_srlz.save(user=prim_data)
        else:  
            return Response(acad_srlz.errors,status=status.HTTP_400_BAD_REQUEST)

        #update employee Experience
        experience=request.data['exp']
        instances=[]
        new_instances=[]
        for exp in experience:
            try:
                obj=get_object_or_404(EmployeeExperience,pk=exp['id'])
                obj_srlz=EmployeeExperienceSerializer(obj,exp)
                if obj_srlz.is_valid():
                    obj_srlz.save()
                    instances.append(exp['id'])
            except:
                new_instances.append(exp)
        EmployeeExperience.objects.filter(user=prim_data).exclude(id__in=instances).delete()  
        exp_srlz = EmployeeExperienceSerializer(data=new_instances, many=True)
        if exp_srlz.is_valid():
            exp_srlz.save(user=prim_data,added_by=prim_data)
        else:  
            return Response(acad_srlz.errors,status=status.HTTP_400_BAD_REQUEST)

        #update reporting
        emp_reporting=request.data['reporting']
        instances=[]
        new_instances=[]
        for rep in emp_reporting:
            try:
                obj=get_object_or_404(reporting,pk=rep['sno'])
                obj_srlz=reportingSerializer(obj,rep)
                if obj_srlz.is_valid():
                    obj_srlz.save()
                    instances.append(rep['sno'])
                else:
                    return Response(obj_srlz.errors,status=status.HTTP_400_BAD_REQUEST)
            except:
                new_instances.append(rep)

        reporting.objects.filter(user=prim_data).exclude(sno__in=instances).delete()  
        rep_srlz = reportingSerializer(data=new_instances, many=True)
        if rep_srlz.is_valid():
            rep_srlz.save(user=prim_data)
        else:  
            return Response(rep_srlz.errors,status=status.HTTP_400_BAD_REQUEST)

        #update Arrreporting
        emp_reporting=request.data['aar']
        instances=[]
        new_instances=[]
        for rep in emp_reporting:
            try:
                obj=get_object_or_404(AarReporting,pk=rep['sno'])
                obj_srlz=AarReportingSerializer(obj,rep)
                if obj_srlz.is_valid():
                    obj_srlz.save()
                    instances.append(rep['sno'])
                else:
                    return Response(obj_srlz.errors,status=status.HTTP_400_BAD_REQUEST)
            except:
                new_instances.append(rep)
        AarReporting.objects.filter(user=prim_data).exclude(sno__in=instances).delete()  
        rep_srlz = AarReportingSerializer(data=new_instances, many=True)
        if rep_srlz.is_valid():
            rep_srlz.save(user=prim_data)
        else:  
            return Response(rep_srlz.errors,status=status.HTTP_400_BAD_REQUEST)

        #update reporting
        emp_reporting=request.data['sep']
        instances=[]
        new_instances=[]
        for rep in emp_reporting:
            try:
                obj=get_object_or_404(SeperationReporting,pk=rep['sno'])
                obj_srlz=SeperationReportingSerializer(obj,rep)
                if obj_srlz.is_valid():
                    obj_srlz.save()
                    instances.append(rep['sno'])
                else:
                    return Response(obj_srlz.errors,status=status.HTTP_400_BAD_REQUEST)
            except:
                new_instances.append(rep)

        SeperationReporting.objects.filter(user=prim_data).exclude(sno__in=instances).delete()  
        rep_srlz = SeperationReportingSerializer(data=new_instances, many=True)
        if rep_srlz.is_valid():
            rep_srlz.save(user=prim_data)
        else:  
            return Response(rep_srlz.errors,status=status.HTTP_400_BAD_REQUEST)
        return Response({'data':'Data Updated Successfully'},status=status.HTTP_202_ACCEPTED)

            




    
