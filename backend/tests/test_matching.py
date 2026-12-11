from app.matching import compare,find_matches

def report(**kw):
    base={'id':1,'report_type':'lost','item_name':'Black Casio calculator','category':'Electronics','description':'scientific calculator with cracked corner','brand':'Casio','colour':'Black','location':'Computer Lab 2','report_date':'2026-12-10','status':'Open'};base.update(kw);return base
def test_exact_match():
    result=compare(report(),report(id=2,report_type='found'))
    assert result['score']>=85 and result['classification']=='Strong Match'
def test_no_match():
    result=compare(report(),report(id=2,report_type='found',item_name='Blue water bottle',category='Personal belongings',description='insulated bottle',brand='',colour='Blue',location='Library'))
    assert result['score']<40
def test_missing_fields_safe():
    result=compare(report(description='',colour='',location='',report_date=None),report(id=2,report_type='found',description='',colour='',location='',report_date=None))
    assert 0<=result['score']<=100
def test_direction_and_inactive_filter():
    found=report(id=2,report_type='found');closed=report(id=3,report_type='found',status='Closed')
    assert len(find_matches(report(),[found,closed]))==1
