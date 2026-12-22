"""Tạo bản phân tích từ đúng một lần đo đầy đủ. Không sửa các CSV nguồn."""
from pathlib import Path
import csv, sys, math, statistics as st, datetime, itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from copy import deepcopy

root=Path(__file__).resolve().parents[1]
if len(sys.argv)>1:
    base=Path(sys.argv[1]).resolve()
else:
    runs=[p.parent for p in (root/'results').glob('TV3_*/machine_TV3.txt') if not p.parent.name.endswith('.partial')]
    if not runs: sys.exit('Chay 1_Do_TV3.cmd truoc.')
    base=max(runs,key=lambda x:(x/'machine_TV3.txt').stat().st_mtime)
print(base)
trial=(base/'MAY_THU.txt').exists()
label='CHẠY THỬ LINUX • KHÔNG DÙNG ĐỂ NỘP' if trial else 'TV3  /  '+base.name
machine=(base/('MAY_THU.txt' if trial else 'machine_TV3.txt')).read_text(encoding='utf-8-sig')
ids='QS1 QS2 QS3 QS4 QS5 QS6 MS HS'.split()
colors='#1F77B4 #FF7F0E #2CA02C #D62728 #9467BD #8C564B #7F7F7F #000000'.split()
types=dict(random='Ngẫu nhiên',sorted='Tăng dần',reversed='Giảm dần',dup='Nhiều giá trị trùng')
sizes=[1000*2**i for i in range(8)]
metrics=dict(time_ms='Thời gian (ms)',cmp='Số phép so sánh',assign='Số phép gán')
def read(name):
    with (base/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def check(ok,msg):
    if not ok:raise ValueError(msg)
def key(row):return row['algo'],row['datatype'],int(row['n'])
raw=read('raw_ALL.csv')
summary=read('summary.csv')
data={key(r):r for r in summary}
groups={k:{} for k in itertools.product(ids,types,sizes)}
check(len(raw)==1280 and len(summary)==len(data)==256 and groups.keys()==data.keys(),'Sai so luong hoac thieu nhom')
for row in raw:
    check(row['ok'] in ('1','true'),'Sap xep sai')
    groups[key(row)][int(row['rep'])]=row
for a in ids:
    check(read('raw_'+a+'.csv')==[r for r in raw if r['algo']==a],a+' CSV sai')
for k,g in groups.items():
    check(set(g)==set(range(5)) and int(data[k]['reps'])==5,'Thieu rep')
    for m in [*metrics,'calls','max_depth']:
        v=[float(r[m]) for r in g.values()]
        check(all(math.isfinite(t) and t>=0 for t in v),'Gia tri sai')
        for suffix,fn in [('_mean',st.mean),('_std',st.stdev)]:
            check(math.isclose(float(data[k][m+suffix]),fn(v),rel_tol=1e-6,abs_tol=1e-8),str(k)+m+suffix)
out=base/('Bao_cao_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
figs=out/'figs'
figs.mkdir(parents=True)
def get(a,t,n,m='time_ms',s='mean'):return float(data[a,t,n][m+'_'+s])
def pm(a,t,m='time_ms'):
    d=3 if m=='time_ms' else 0
    return f'{get(a,t,128000,m):.{d}f} ± {get(a,t,128000,m,"std"):.{d}f}'
def ranking(t):return sorted(ids,key=lambda a:get(a,t,128000))
def model(a,t):
    if t=='dup' and a=='QS6':return 'n'
    if (a=='QS1' and t in ['sorted','reversed']) or (a in ids[:4] and t=='dup'):return 'n²'
    return 'n log₂ n'
def scale(k,n):return n*n if k=='n²' else n if k=='n' else n*math.log2(n)
def tick(x,pos):
    for v,u in [(1e9,'G'),(1e6,'M'),(1e3,'k'),(1,'')]:
        if x>=v:return f'{x/v:g}{u}'
    return f'{x:g}'
plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','Liberation Serif','DejaVu Serif'],'font.size':12})
num=0
models=[]
for t,title in types.items():
    for m,ytitle in metrics.items():
        for group,algos in [('cum3',ids[-2:]),('all',ids)]:
            num+=1
            fig,ax=plt.subplots(figsize=(11.2,7))
            fig.subplots_adjust(left=.105,bottom=.19,right=.795,top=.85)
            ax.set_xscale('log',base=2)
            zeros=[]
            for a in algos:
                i=ids.index(a)
                y=np.array([get(a,t,n,m) for n in sizes])
                err=np.array([get(a,t,n,m,'std') for n in sizes])
                k=model(a,t)
                if not all(y>0):zeros.append(a)
                else:
                    f=np.array([scale(k,n) for n in sizes])
                    c=np.exp(np.log(y[-4:]/f[-4:]).mean())
                    models.append([t,m,a,k,c])
                    ax.plot(sizes,c*f,'--',color=colors[i],alpha=.78,lw=1.35)
                ax.errorbar(sizes,y,yerr=err,fmt='os^D*XP.'[i]+'-',color=colors[i],label=a+'   '+(k if a not in zeros else '•'),capsize=3,lw=1.2,ms=6)
            if zeros:ax.set_yscale('symlog',linthresh=1)
            else:ax.set_yscale('log')
            ax.set_xlim(780,164000)
            ax.set_xticks(sizes,[str(n//1000)+'k' for n in sizes])
            ax.yaxis.set_major_formatter(FuncFormatter(tick))
            ax.grid(True,alpha=.21)
            ax.spines[['top','right']].set_visible(False)
            ax.set_xlabel('Số phần tử n')
            ax.set_ylabel(ytitle)
            ax.legend(loc='center left',bbox_to_anchor=(1,.5),frameon=False,fontsize=11)
            fig.text(.065,.925,f'Hình {num:02}   /   {title}     •     {ytitle}',size=19,weight='bold',color='#123956')
            fig.text(.065,.055,'Trung bình ± 1 độ lệch chuẩn (5 lần). Nét đứt là đường tham chiếu c·f(n).'+('  • Có số 0, dùng symlog.' if zeros else ''),size=11)
            fig.text(.065,.021,label,size=9,color='#9e442c')
            fig.savefig(figs/f'fig_{m.split("_")[0]}_{t}_{group}.png',dpi=155)
            plt.close(fig)
def export(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
export('he_so.csv',[['datatype','metric','algo','f','c'],*dict.fromkeys(map(tuple,models))])
export('n128000.csv',[['datatype','algo','time_ms ± SD','cmp ± SD','assign ± SD']]+[[t,a,*[pm(a,t,m) for m in metrics]] for t in types for a in ids])
from functools import lru_cache
@lru_cache(None)
def ms_average(n):
    if n<=1:return 0
    a=n//2
    b=n-a
    return ms_average(a)+ms_average(b)+n-a/(b+1)-b/(a+1)
def theory(a,n):
    if a=='QS2':return 2*(n+1)*sum(1/i for i in range(1,n+1))-4*n
    if a=='MS':return ms_average(n)
    return 2*n*math.log2(n)
def delta(a,n):return 100*abs(get(a,'random',n,'cmp')/theory(a,n)-1)
export('sai_so.csv',[['algo','n','cmp','reference','abs_pct']]+[[a,n,get(a,'random',n,'cmp'),theory(a,n),delta(a,n)] for a in ('QS2','MS','HS') for n in sizes])
def ns(a,n):return 1e6*get(a,'random',n)/n
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2.2)
sec.top_margin=sec.bottom_margin=Cm(2)
style=doc.styles['Normal']
style.font.name='Times New Roman';style.font.size=Pt(12)
style.paragraph_format.space_after=Pt(6)
style.paragraph_format.line_spacing=1.12
sec.header.paragraphs[0].text='ĐỀ 5    /    QUICKSORT                                      NGUYỄN QUỐC THÁI    •    TV3'
footer=sec.footer.paragraphs[0]
footer.add_run(label+'       /       ').font.color.rgb=RGBColor.from_string('97452C')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
def h(txt):doc.add_heading(txt,level=1)
def sub(txt):doc.add_heading(txt,level=2)
def p(txt):doc.add_paragraph(txt)
def page(txt):
    title=doc.add_heading(txt,level=1)
    title.paragraph_format.page_break_before=True
def table(rows):
    tb=doc.add_table(rows=0,cols=len(rows[0]))
    tb.style='Table Grid'
    for idx,row in enumerate(rows):
        cells=tb.add_row().cells
        for cell,v in zip(cells,row):
            shade=OxmlElement('w:shd')
            shade.set(qn('w:fill'),'174465' if not idx else ('EBF3F6' if idx%2 else 'FFFFFF'))
            cell._tc.get_or_add_tcPr().append(shade)
            par=cell.paragraphs[0]
            par.paragraph_format.space_after=Pt(2);par.paragraph_format.space_before=Pt(2)
            run=par.add_run(str(v));run.font.size=Pt(10)
            if not idx:run.bold=True;run.font.color.rgb=RGBColor.from_string('FFFFFF')
h('So sánh sáu biến thể QuickSort với MergeSort và HeapSort')
p(label)
if trial:p('Bản này kiểm tra quy trình trên Linux. Cần đo lại trên máy TV3 trước khi sử dụng kết quả trong báo cáo nhóm.')
sub('1.4   Cấu trúc báo cáo')
p('Chương 1 nêu bài toán và tiêu chí đánh giá. Chương 2 phân tích cách chọn chốt, cách phân hoạch, hai thuật toán đối chứng và kết quả trên bốn loại đầu vào. Chương 3 tổng kết các đánh đổi về thời gian, bộ nhớ và độ ổn định.')
sub('2.2   Công cụ và môi trường')
p(machine.strip())
for tv in ['TV1','TV2']:
    f=root/'results'/('machine_'+tv+'.txt')
    p(tv+'  •  '+(' | '.join(f.read_text(encoding='utf-8-sig').splitlines()[1:5]) if f.exists() else 'Cần bổ sung cấu hình từ thành viên phụ trách.'))
sub('Cách đo')
p('Mỗi thuật toán xử lý cùng 160 mảng gồm bốn loại, tám kích thước và năm lần lặp. Mỗi lượt kiểm tra kết quả với std::sort. Chương trình tách lần đếm phép toán và lần đo bằng steady_clock. Với n ≤ 4.000, thời gian là trung bình của 20 lượt trên các bản sao độc lập. Việc sao chép đầu vào nằm ngoài khoảng đo.')
p('Các bảng dùng trung bình và độ lệch chuẩn mẫu của năm lần đo. Mỗi SWAP tính ba phép gán, kể cả khi hai chỉ số trùng nhau. SET tính một phép gán.')
for path in sorted((root/'tv3/ly_thuyet').glob('*.docx')):
    source=Document(path)
    page(source.paragraphs[0].text)
    for node in list(source._element.body)[1:]:
        if not node.tag.endswith('sectPr'):doc._element.body.insert(-1,deepcopy(node))
page('2.7.3   Hai thuật toán đối chứng')
p('Đầu vào là mảng số nguyên. Sau khi sắp xếp, mảng tăng không giảm và giữ nguyên số lần xuất hiện của từng giá trị. Hai hàm nhận seed để thống nhất giao diện và không dùng số ngẫu nhiên.')
sub('MergeSort   /   src/ms.cpp')
p('Chia đoạn [lo, hi) tại mid. Sau khi sắp xếp từng nửa, sao chép đoạn sang mảng phụ. Ở mỗi bước, phần đầu đã ghi chứa đúng các phần tử nhỏ nhất đã lấy ra theo thứ tự tăng. Ưu tiên nửa trái khi bằng nhau giúp giữ thứ tự của các phần tử bằng khóa.')
p('Mã giả\nMS(l, r) → nếu r − l ≤ 1 thì dừng.\nm ← l + ⌊(r − l)/2⌋. Gọi MS(l, m) và MS(m, r).\nSao chép a[l:r] sang tmp. Đặt i ← l, j ← m.\nVới k từ l đến r − 1, lấy đầu nhỏ hơn còn lại từ tmp và ghi vào a[k].')
p('Ví dụ [4, 1, 3, 2] tách thành [4, 1] và [3, 2]. Hai nửa sau khi sắp là [1, 4] và [2, 3]. Lần trộn cuối chọn lần lượt 1, 2, 3, 4. Thời gian Θ(n log₂ n), mảng phụ Θ(n), ngăn xếp Θ(log n).')
sub('HeapSort   /   src/hs.cpp')
p('Dựng đống cực đại từ nút cha cuối về gốc. Mỗi bước chuyển giá trị lớn nhất sang cuối đoạn chưa sắp. Phần đuôi đã cố định tăng dần. Chỉ gốc có thể vi phạm tính chất đống sau phép đổi nên chỉ cần vun xuống từ gốc.')
p('Mã giả\nVới i từ ⌊n/2⌋ − 1 về 0, vun xuống tại i trong đống n phần tử.\nVới e từ n − 1 về 1, đổi a[0] với a[e] rồi vun xuống tại 0 trên e phần tử. Khi vun, chọn con lớn hơn và dừng nếu cha không nhỏ hơn con.')
p('Ví dụ [4, 1, 3, 2] tạo đống [4, 2, 3, 1]. Sau mỗi lần lấy gốc và vun lại thu được [3, 2, 1, 4], [2, 1, 3, 4], [1, 2, 3, 4]. Dựng đống Θ(n), thời gian xấu nhất Θ(n log₂ n), bộ nhớ phụ O(1). Đổi xa có thể đảo thứ tự các khóa bằng nhau.')
sub('Kiểm thử bằng tay')
table([['Mảng [2, 1]','So sánh','Gán','Lời gọi','Độ sâu'],['MS',1,4,3,2],['HS',1,3,0,0]])
page('2.7.4   Mô phỏng từng bước')
p('Viewer lưu ảnh chụp mảng và chỉ số tại mỗi bước. Phím 1–6 chọn QS1–QS6, 7 chọn MS, 8 chọn HS. Dùng A và D để lùi và tiến, Space để chạy hoặc dừng, R để về đầu. QS2 dùng seed 0 để lặp lại cùng chuỗi chốt trên cùng thư viện C++.')
p('Với MS, khi ghi từ mảng phụ, một giá trị có thể xuất hiện tạm thời ở hai vị trí. Với HS, phần tử vừa được cố định nằm ngoài phạm vi đống còn hoạt động. Hai cơ chế này giải thích sự khác biệt giữa các trạng thái trung gian.')
for a in ['MS','HS']:
    img=root/'tv3'/(a+'.png')
    if img.exists():doc.add_picture(str(img),width=Cm(12))
sub('2.8.1   Sắp xếp mảng • LeetCode 912')
p('Bản phối hợp với TV1. Lời giải dùng MergeSort với một mảng phụ cấp phát một lần. Mỗi mức xử lý tổng cộng Θ(n) phần tử. Có Θ(log n) mức nên thời gian Θ(n log n) và bộ nhớ phụ Θ(n). Mã nguồn nằm trong tv3/leetcode/912.cpp.')
sub('2.8.4   Lũy thừa nhanh • LeetCode 50')
p('Đổi số mũ sang long long trước khi lấy trị tuyệt đối để xử lý INT_MIN. Nếu mũ âm thì đảo cơ số. Mỗi vòng lặp nhân kết quả với cơ số khi số mũ lẻ, chia đôi số mũ và bình phương cơ số nếu còn vòng tiếp theo. Tích của kết quả tạm với lũy thừa còn lại giữ nguyên. Thời gian O(log(|n|+1)) với mũ khác 0, bộ nhớ O(1).')
p('Cần đính kèm ảnh Accepted và thời gian thực tế sau khi nộp từng bài trên LeetCode.')
page('2.9.3   MergeSort và HeapSort')
p('Tại n = 128.000, đơn vị thời gian là ms. Cột cuối bằng thời gian HS chia cho thời gian MS. Tỉ số lớn hơn 1 nghĩa là MS mất ít thời gian hơn.')
table([['Dữ liệu','MS','HS','HS / MS']]+[[title,pm('MS',t),pm('HS',t),f"{get('HS',t,128000)/get('MS',t,128000):.2f}"] for t,title in types.items()])
p('MS luôn sao chép ra mảng phụ rồi ghi lại nên số phép gán không phụ thuộc thứ tự đầu vào. HS chỉ đổi chỗ khi cần trong quá trình vun. Số phép gán của HS thay đổi theo đường đi của từng phần tử.')
def picture(name,caption):
    doc.add_picture(str(figs/name),width=Cm(13))
    q=doc.add_paragraph(caption)
    q.runs[0].italic=True
    q.runs[0].font.size=Pt(10)
picture('fig_time_random_cum3.png','Thời gian trên mảng ngẫu nhiên. Khoảng cách giữa hai đường thể hiện tỉ số trên thang log.')
sub('Cách đọc đường tham chiếu')
p('Với mỗi chuỗi, c là trung bình nhân của T(n)/f(n) ở bốn cỡ lớn nhất. Đường nét đứt minh họa tốc độ tăng, không phải dự đoán độc lập. Khi chỉ có 10 khóa, QS6 loại bỏ cả nhóm bằng chốt nên dùng n. Các bản Lomuto có thể tốn bậc hai trên các nhóm trùng. Chi phí gán có thể lệch xa mô hình thời gian. Chuỗi có số 0 dùng thang symlog và bỏ đường khớp cho chuỗi đó.')
for i,t in enumerate(types):
    if i%2==0:page('2.9.4   So sánh tám thuật toán tại n = 128.000' if i==0 else '2.9.4   Dữ liệu giảm dần và trùng khóa')
    sub(types[t])
    order=ranking(t)
    table([['Thuật toán','Thời gian (ms)','So sánh','Gán']]+[[a,*[pm(a,t,m) for m in metrics]] for a in order])
    p(f'{order[0]} có thời gian trung bình thấp nhất ({get(order[0],t,128000):.3f} ms). {order[-1]} mất gấp {get(order[-1],t,128000)/get(order[0],t,128000):.2f} lần. Thứ tự dựa trên trung bình mẫu, chưa kiểm định khác biệt thống kê.')
page('2.9.5   Đối chiếu số phép so sánh')
p('Trên dữ liệu ngẫu nhiên, sai lệch tương đối bằng 100 × |thực nghiệm − tham chiếu| / tham chiếu. Bảng dưới dùng n = 128.000. Tệp sai_so.csv chứa đủ tám cỡ.')
table([['Thuật toán','Thực nghiệm','Tham chiếu','Sai lệch']]+[[a,round(get(a,'random',128000,'cmp')),round(theory(a,128000)),f'{delta(a,128000):.3f}%'] for a in ['QS2','MS','HS']])
p('QS2 dùng kỳ vọng 2(n+1)Hₙ − 4n khi các khóa phân biệt và chốt chọn đều. Hₙ là tổng 1/k từ 1 đến n. Trong dữ liệu sinh ngẫu nhiên vẫn có thể trùng khóa.')
p('MS dùng C(1) = 0. Khi trộn hai nửa dài a và b, C(n) = C(a) + C(b) + n − a/(b+1) − b/(a+1). Hai phân số là độ dài kỳ vọng của phần đuôi không cần so sánh khi một nửa cạn trước, với mọi cách xen kẽ đồng xác suất.')
p('HS dùng mốc 2n log₂ n do mỗi tầng có tối đa hai so sánh khi vun. Đây là số hạng dẫn để đối chiếu, không phải kỳ vọng chính xác. Sai lệch với mốc này không phải tỉ lệ lỗi sắp xếp.')
picture('fig_cmp_random_all.png','Số so sánh trên dữ liệu ngẫu nhiên. Các đường gần nhau có thể trùng trên thang log.')
page('Chi phí trên mỗi phần tử và bộ nhớ đệm')
p('Giữ nguyên loại dữ liệu ngẫu nhiên. Chia thời gian trung bình tính bằng ms cho n rồi nhân 10⁶ để thu được ns/phần tử. Dung lượng dưới đây giả sử mỗi int chiếm bốn byte và chỉ tính mảng đầu vào.')
cache=['QS4','MS','HS']
table([['n','KiB',*cache]]+[[n,f'{n/256:.1f}',*[f'{ns(a,n):.2f}' for a in cache]] for n in sizes])
for a in cache:
    p(f'{a} tăng từ {ns(a,1000):.2f} lên {ns(a,128000):.2f} ns/phần tử ở hai đầu dải đo, tỉ số cuối/đầu là {ns(a,128000)/ns(a,1000):.2f}.')
sub('Vì sao cách truy cập bộ nhớ có thể tạo khác biệt?')
p('QS4 quét tuần tự trong đoạn phân hoạch. Khi các đoạn con nhỏ đi, dữ liệu có thể được tái sử dụng trong cache. MS đọc và ghi tuần tự nhưng cần một mảng phụ nữa. Ở n = 128.000, hai mảng int có tổng dung lượng khoảng 1.000 KiB. HS đi từ cha i xuống con 2i+1 hoặc 2i+2. Khoảng cách chỉ số tăng gần đáy đống nên cùng một lần nạp cache có thể ít hữu ích hơn.')
sub('Giới hạn diễn giải')
p('Với thuật toán Θ(n log n), ngay cả khi chi phí mỗi phép toán không đổi, T(n)/n vẫn có thể tăng theo log n. Cấp phát mảng, dự đoán nhánh, tần số CPU và tải nền cũng ảnh hưởng thời gian. Vì chưa đo cache miss bằng bộ đếm phần cứng, bảng chỉ gợi ý giả thuyết, chưa xác định được ngưỡng cache hay nguyên nhân trực tiếp.')
page('3.1   Kết luận và giới hạn')
p('Ở cỡ lớn nhất, thuật toán có trung bình thời gian thấp nhất trên từng nhóm là '+', '.join(types[t].lower()+' – '+ranking(t)[0] for t in types)+'. Các kết quả này chỉ áp dụng cho môi trường và bộ dữ liệu ghi ở mục 2.2.')
p('Khi cần giữ thứ tự các khóa bằng nhau, MS dùng thêm bộ nhớ để trộn ổn định. Khi ưu tiên bộ nhớ phụ hằng số và tránh đệ quy, HS là phương án phù hợp. Với nhiều khóa trùng, phân hoạch ba nhánh loại bỏ toàn bộ vùng bằng chốt khỏi các lời gọi tiếp theo.')
p('QS1 dùng phần tử cuối làm chốt. Trên mảng tăng, mỗi lần phân hoạch chỉ giảm một phần tử. Số phép so sánh là n(n−1)/2 và độ sâu đạt n. Tăng stack giúp chạy hết phép đo nhưng không cải thiện độ phức tạp.')
picture('fig_time_dup_all.png','So sánh thời gian trên mảng chỉ có mười giá trị có thể xuất hiện.')
sub('Nguồn và công cụ')
p('[1] T. H. Cormen, C. E. Leiserson, R. L. Rivest và C. Stein, Introduction to Algorithms, 3rd ed., MIT Press, 2009.')
p('[2] Nhóm Đề 5, QuickSort_Project, STANDARDS.md, src/ và tools/. https://github.com/phanphucloc2017/QuickSort_Project')
p('[3] LeetCode, bài 50, Pow(x, n) và bài 912, Sort an Array.')
p('[4] OpenAI, ChatGPT, hỗ trợ soạn mã mô phỏng, kiểm thử, phân tích CSV và biên soạn bản thảo TV3, tháng 12/2026.')
doc.save(out/'Phan_TV3.docx')
(out/'Goi_y_slide_10_14.txt').write_text(label+'\n\n'+'\n\n'.join([
'10. MergeSort giữ thứ tự khóa bằng nhau. Minh họa bằng MS.png, giải thích mảng phụ và cách lấy phần tử trái khi bằng nhau.',
'11. HeapSort vun đống bằng vòng lặp. Minh họa bằng HS.png, giải thích vì sao số lời gọi đệ quy bằng 0.',
'12. Trên 128.000 phần tử ngẫu nhiên, MS mất '+pm('MS','random')+' ms, HS mất '+pm('HS','random')+' ms. Dùng fig_time_random_cum3.png.',
'13. Ở n = 128.000, thời gian trung bình thấp nhất theo từng loại dữ liệu là '+', '.join(types[t]+' '+ranking(t)[0]+' ('+pm(ranking(t)[0],t)+' ms)' for t in types)+'. Dùng fig_time_dup_all.png và giải thích vùng bằng chốt.',
'14. Kết luận chung cần thống nhất với TV1 và TV2. Chọn theo phân bố khóa, tính ổn định và bộ nhớ. Thời gian không đủ để suy ra số cache miss.']),encoding='utf-8-sig')
print('PASS 1280 / 256 / 24 PNG:',out)

# Dùng cùng số liệu đã kiểm tra cho bản trình chiếu.
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape
vals={'@LABEL@':label}
for a in ['MS','HS']:
    vals['@'+a+'@']=pm(a,'random')+' ms'
    vals['@CMP'+a+'@']=f"{get(a,'random',128000,'cmp'):,.0f}".replace(',',' ')+' so sánh trung bình'
for i,t in enumerate(types):
    winner=ranking(t)[0]
    vals[f'@ID{i}@']=winner
    vals[f'@TIME{i}@']=pm(winner,t)+' ms'
with ZipFile(root/'tv3/mau_slide.dat') as src, ZipFile(out/'Slide_TV3_10-14.pptx','w',ZIP_DEFLATED) as dst:
    for f in src.namelist():
        buf=src.read(f)
        if f.startswith('ppt/slides/slide') and f.endswith('.xml'):
            for token,val in vals.items():
                buf=buf.replace(token.encode(),escape(val).encode())
        dst.writestr(f,buf)
print('Word + PowerPoint + 24 PNG OK')
