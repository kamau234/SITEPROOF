from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import *

ROLE_ORDER={'WORKER':1,'SUPERVISOR':2,'MANAGER':3,'ADMIN':4}

def login_view(request):
 if request.user.is_authenticated:
  return redirect('dashboard')
 form=AuthenticationForm(request,data=request.POST or None)
 if request.method=='POST' and form.is_valid():
  login(request,form.get_user()); return redirect('dashboard')
 return render(request,'core/login.html',{'form':form})

def membership_for(request):
 m=request.user.memberships.select_related('organisation').filter(status='ACTIVE').first() if request.user.is_authenticated else None
 if request.user.is_authenticated and not m:
  return None
 return m

def require_org(request):
 m=membership_for(request)
 if not m: raise Http404('No active organisation membership')
 return m

def org_objects(request, model):
 m=require_org(request)
 return model.objects.filter(organisation=m.organisation)

@login_required
def dashboard(request):
 m=require_org(request); o=m.organisation
 sites=Site.objects.filter(organisation=o,status='ACTIVE')
 shifts=Shift.objects.filter(organisation=o)
 attendance=AttendanceEvent.objects.filter(organisation=o)
 issues=Incident.objects.filter(organisation=o).exclude(status='RESOLVED')
 from django.db.models import Count
 return render(request,'core/dashboard.html',{'membership':m,'sites':sites,'shift_count':shifts.count(),'attendance_flags':attendance.filter(needs_review=True).count(),'open_issues':issues.count(),'recent_shifts':shifts.select_related('site').order_by('-shift_date','-planned_start')[:8],'recent_issues':issues.select_related('site').order_by('-opened_at')[:6]})

@login_required
def sites(request):
 m=require_org(request)
 if request.method=='POST':
  client_id=request.POST.get('client'); client=get_object_or_404(Client,id=client_id,organisation=m.organisation)
  Site.objects.create(organisation=m.organisation,client=client,name=request.POST['name'],address_text=request.POST.get('address',''),latitude=request.POST.get('latitude') or None,longitude=request.POST.get('longitude') or None)
  messages.success(request,'Site created.')
 return render(request,'core/sites.html',{'membership':m,'objects':Site.objects.filter(organisation=m.organisation).select_related('client'),'clients':Client.objects.filter(organisation=m.organisation,'status') if False else Client.objects.filter(organisation=m.organisation,status='ACTIVE')})

@login_required
def workforce(request):
 m=require_org(request)
 return render(request,'core/workforce.html',{'membership':m,'objects':StaffProfile.objects.filter(membership__organisation=m.organisation).select_related('membership','membership__user')})

@login_required
def shifts(request):
 m=require_org(request); o=m.organisation
 if request.method=='POST':
  site=get_object_or_404(Site,id=request.POST['site'],organisation=o)
  from datetime import date
  s=Shift.objects.create(organisation=o,site=site,shift_date=request.POST['shift_date'],planned_start=request.POST['planned_start'],planned_end=request.POST['planned_end'])
  for membership_id in request.POST.getlist('staff'):
   mem=get_object_or_404(Membership,id=membership_id,organisation=o)
   ShiftAssignment.objects.create(shift=s,membership=mem)
  messages.success(request,'Shift scheduled.')
 return render(request,'core/shifts.html',{'membership':m,'objects':Shift.objects.filter(organisation=o).select_related('site').prefetch_related('assignments__membership__user').order_by('-shift_date','-planned_start'),'sites':Site.objects.filter(organisation=o,status='ACTIVE'),'staff':Membership.objects.filter(organisation=o,status='ACTIVE').select_related('user')})

@login_required
def attendance(request):
 m=require_org(request)
 if request.method=='POST':
  assignment=get_object_or_404(ShiftAssignment,id=request.POST['assignment'],shift__organisation=m.organisation)
  AttendanceEvent.objects.create(organisation=m.organisation,assignment=assignment,event_type=request.POST['event_type'],client_recorded_at=timezone.now(),source='WEB',sync_id=request.POST.get('sync_id') or __import__('uuid').uuid4().hex)
  messages.success(request,'Attendance event recorded.')
 return render(request,'core/attendance.html',{'membership':m,'events':AttendanceEvent.objects.filter(organisation=m.organisation).select_related('assignment__shift__site','assignment__membership__user').order_by('-client_recorded_at')[:100],'assignments':ShiftAssignment.objects.filter(shift__organisation=m.organisation).select_related('shift__site','membership__user')})

@login_required
def issues(request):
 m=require_org(request)
 if request.method=='POST':
  site=get_object_or_404(Site,id=request.POST['site'],organisation=m.organisation)
  Incident.objects.create(organisation=m.organisation,site=site,category=request.POST['category'],severity=request.POST['severity'],description=request.POST['description'])
  messages.success(request,'Issue recorded.')
 return render(request,'core/issues.html',{'membership':m,'objects':Incident.objects.filter(organisation=m.organisation).select_related('site','owner').order_by('-opened_at'),'sites':Site.objects.filter(organisation=m.organisation,status='ACTIVE')})

@login_required
@require_POST
def resolve_issue(request,pk):
 m=require_org(request); issue=get_object_or_404(Incident,pk=pk,organisation=m.organisation)
 issue.status='RESOLVED'; issue.resolved_at=timezone.now(); issue.save(update_fields=['status','resolved_at','updated_at'])
 AuditEvent.objects.create(organisation=m.organisation,actor=request.user,action='issue.resolved',object_type='Incident',object_id=str(issue.id),reason=request.POST.get('reason',''))
 messages.success(request,'Issue resolved.')
 return redirect('issues')

@login_required
def reports(request):
 m=require_org(request)
 if request.method=='POST':
  from django.http import HttpResponse
  from .reporting import build_report_text
  body=build_report_text(m.organisation,request.POST.get('client',''),request.POST.get('period',''))
  response=HttpResponse(body,content_type='text/plain'); response['Content-Disposition']='attachment; filename="siteproof-report.txt"'; return response
 return render(request,'core/reports.html',{'membership':m,'clients':Client.objects.filter(organisation=m.organisation,status='ACTIVE')})

@login_required
def settings_view(request):
 m=require_org(request)
 return render(request,'core/settings.html',{'membership':m,'organisation':m.organisation,'memberships':Membership.objects.filter(organisation=m.organisation).select_related('user')})
