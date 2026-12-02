# -*- coding: utf-8 -*-
"""生成《英文阅读 · 边读边查》iPhone/iPad 安装与使用手册（PDF）。"""
from fpdf import FPDF

ACCENT = (67, 97, 238)
ACCENT_DARK = (58, 86, 212)
INK = (33, 38, 54)
MUTED = (105, 114, 130)
LINE = (228, 231, 240)
LIGHT_BG = (243, 245, 251)
WARN_BG = (255, 247, 231)
WARN = (176, 116, 18)
OK_BG = (232, 244, 236)
OK = (30, 120, 70)


class Manual(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.add_font('Deng', '', 'C:/Windows/Fonts/Deng.ttf')
        self.add_font('Deng', 'B', 'C:/Windows/Fonts/Dengb.ttf')
        self.add_font('Consola', '', 'C:/Windows/Fonts/consola.ttf')
        self.set_auto_page_break(auto=True, margin=20)
        self.set_margins(18, 18, 18)
        self.set_title('英文阅读 · 边读边查 — 安装与使用手册')

    def footer(self):
        self.set_y(-15)
        self.set_font('Deng', '', 8.5)
        self.set_text_color(*MUTED)
        self.cell(0, 10, f'第 {self.page_no()} 页', align='C')

    def _ink(self):
        self.set_text_color(*INK)

    def section(self, num, title):
        if self.get_y() > 245:
            self.add_page()
        self.ln(4)
        self.set_fill_color(*ACCENT)
        self.rect(18, self.get_y(), 4, 9, 'F')
        self.set_xy(26, self.get_y() - 0.5)
        self.set_font('Deng', 'B', 16)
        self._ink()
        self.cell(0, 10, f'{num}  {title}')
        self.ln(12)
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.4)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(5)

    def sub(self, text):
        if self.get_y() > 255:
            self.add_page()
        self.ln(3)
        self.set_font('Deng', 'B', 12.5)
        self.set_text_color(*ACCENT_DARK)
        self.cell(0, 8, text)
        self.ln(10)

    def body(self, text, size=10.5):
        self.set_font('Deng', '', size)
        self._ink()
        self.multi_cell(0, 6.2, text, align='L')
        self.ln(2)

    def bullet(self, text, size=10.5):
        self.set_font('Deng', '', size)
        self._ink()
        self.set_x(20)
        self.cell(5, 6.2, '•')
        self.multi_cell(0, 6.2, text, align='L')
        self.ln(1.5)

    def step(self, n, title, bodytext):
        if self.get_y() > 245:
            self.add_page()
        y = self.get_y()
        self.set_fill_color(*ACCENT)
        self.ellipse(18, y, 7, 7, 'F')
        self.set_xy(18, y + 0.2)
        self.set_font('Deng', 'B', 11)
        self.set_text_color(255, 255, 255)
        self.cell(7, 6, str(n), align='C')
        self._ink()
        self.set_xy(29, y)
        self.set_font('Deng', 'B', 11.5)
        self.cell(0, 7, title)
        self.ln(9)
        if bodytext:
            self.set_font('Deng', '', 10)
            self._ink()
            self.set_x(29)
            self.multi_cell(0, 6, bodytext, align='L')
            self.ln(2)
        self.ln(2)

    def code(self, text):
        self.set_font('Deng', '', 10)
        lines = text.split('\n')
        h = len(lines) * 5.4 + 7
        y = self.get_y()
        if y + h > 275:
            self.add_page()
            y = self.get_y()
        self.set_fill_color(244, 246, 250)
        self.set_draw_color(*LINE)
        self.rect(18, y, 174, h, 'DF')
        self.set_xy(23, y + 3.5)
        self.set_text_color(40, 44, 60)
        self.multi_cell(164, 5.4, text)
        self.set_y(y + h + 3)
        self._ink()

    def note(self, text, kind='info'):
        if kind == 'warn':
            bg, fg, icon = WARN_BG, WARN, '【注意】'
        elif kind == 'ok':
            bg, fg, icon = OK_BG, OK, '【提示】'
        else:
            bg, fg, icon = LIGHT_BG, ACCENT_DARK, '【说明】'
        self.set_font('Deng', '', 9.5)
        self.set_text_color(*fg)
        self.set_fill_color(*bg)
        self.set_x(18)
        self.multi_cell(174, 5.8, icon + text, align='L', fill=True)
        self.ln(2.5)
        self._ink()

    def qa(self, q, a):
        if self.get_y() > 250:
            self.add_page()
        self.ln(2)
        self.set_font('Deng', 'B', 11)
        self._ink()
        self.multi_cell(0, 6.4, 'Q：' + q, align='L')
        self.ln(0.5)
        self.set_font('Deng', '', 10)
        self.set_text_color(*MUTED)
        self.multi_cell(0, 6.2, 'A：' + a, align='L')
        self.ln(3)
        self._ink()


def build():
    pdf = Manual()

    # ============ 封面 ============
    pdf.add_page()
    pdf.set_fill_color(*ACCENT)
    pdf.rect(0, 0, 210, 7, 'F')
    pdf.image('icons/icon-512.png', x=(210 - 52) / 2, y=52, w=52, h=52)
    pdf.ln(112)
    pdf.set_font('Deng', 'B', 30)
    pdf.set_text_color(*INK)
    pdf.cell(0, 14, '英文阅读 · 边读边查', align='C')
    pdf.ln(16)
    pdf.set_font('Deng', '', 15)
    pdf.set_text_color(*MUTED)
    pdf.cell(0, 9, 'iPhone / iPad 安装与使用手册', align='C')
    pdf.ln(10)
    pdf.set_font('Deng', '', 11)
    pdf.set_text_color(*INK)
    pdf.cell(0, 8, '导入英文 PDF · 长按选词 · 发音 + 音标 + 中文释义 · 完全离线', align='C')
    pdf.ln(48)
    pdf.set_font('Deng', '', 10)
    pdf.set_text_color(160, 165, 178)
    pdf.cell(0, 8, '版本 1.0  ·  2026 年 12 月', align='C')

    # ============ 一、简介 ============
    pdf.add_page()
    pdf.section('一', 'App 简介')
    pdf.body('「英文阅读 · 边读边查」是一款安装在 iPhone / iPad 上的英文文章阅读工具。'
             '它可以把英文 PDF 文章像电子书一样阅读，遇到不认识的单词，长按即可：')
    pdf.bullet('朗读整词发音（iOS 内置英语语音）')
    pdf.bullet('显示音标（国际音标）')
    pdf.bullet('显示中文释义（内置离线英汉词典，约 9 万词条，含不规则词形）')
    pdf.bullet('一键收藏到「生词本」，随时回顾')
    pdf.ln(2)
    pdf.note('本 App 完全离线运行：PDF 解析库、词典、界面资源在首次打开后全部缓存到本地，之后无需联网。', 'ok')

    # ============ 二、准备 ============
    pdf.section('二', '安装前准备')
    pdf.body('安装只需三步：① 把 App 部署到一个网址上 → ② 用 iPhone/iPad 的 Safari 打开 → ③ 添加到主屏幕。'
             '开始前请确认：')
    pdf.bullet('一台电脑（Windows 或 Mac 均可），用于部署 App；')
    pdf.bullet('一台 iPhone 或 iPad（iOS 12 及以上均可）；')
    pdf.bullet('电脑和手机能上网（部署时需联网，装好后使用可离线）。')
    pdf.ln(2)
    pdf.note('为什么必须部署到网址？因为「添加到主屏幕」的网页 App 需要通过 HTTPS 访问才能正常安装并支持离线缓存。'
             '局域网 http 地址只能临时体验功能，无法真正安装。', 'info')

    # ============ 三、部署 ============
    pdf.section('三', '第 1 步：把 App 部署到网上（四选一）')

    pdf.sub('方式 A：Netlify（最推荐，最简单）')
    pdf.step(1, '访问 Netlify',
             '用电脑浏览器打开 netlify.com，点击「Sign up」注册一个免费账号（可用 GitHub 或邮箱登录）。')
    pdf.step(2, '拖拽上传项目文件夹',
             '登录后进入控制台「Sites」页面，把本项目所在的整个文件夹「英文文章阅读APP」直接拖入网页中间的拖放区，等待上传完成。')
    pdf.step(3, '获取网址',
             '部署成功后 Netlify 会自动生成一个网址，形如 https://xxxxx.netlify.app。记下这个网址，第 2 步要用。')

    pdf.sub('方式 B：GitHub Pages（免费，需 GitHub 账号）')
    pdf.step(1, '新建仓库',
             '登录 github.com，点击右上角「+」→「New repository」，仓库名随意（如 en-reader），选择 Public（公开），点击创建。')
    pdf.step(2, '上传项目文件',
             '进入新仓库，点击「uploading an existing file」，把本项目所有文件（index.html、app.js、dict.json、vendor 文件夹、icons 文件夹等）全部拖入上传并 Commit。')
    pdf.step(3, '开启 Pages',
             '进入仓库 Settings → 左侧 Pages → Source 选择 main 分支、根目录（/ ），保存。稍等 1 分钟，页面会给出网址 https://你的用户名.github.io/仓库名/。')

    pdf.sub('方式 C：国内对象存储（国内访问更快）')
    pdf.body('如果经常在国内使用，可把项目上传到阿里云 OSS 或腾讯云 COS，开启「静态网站托管」功能即可得到一个 HTTPS 网址。'
             '总体步骤：创建存储桶 → 开启静态网站 → 上传全部文件 → 记下访问域名。')

    pdf.sub('方式 D：局域网临时测试（可选）')
    pdf.body('只想先在电脑上快速验证功能、不追求安装到手机，可以临时用本地服务器：')
    pdf.code('cd 英文文章阅读APP\npython -m http.server 8000')
    pdf.body('然后在电脑浏览器打开 http://localhost:8000 即可测试。')
    pdf.note('http:// 非 localhost 时浏览器会禁用离线缓存与安装功能，因此局域网地址只能验证功能，不能验证离线安装。', 'warn')

    # ============ 四、安装到主屏幕 ============
    pdf.section('四', '第 2 步：在 iPhone / iPad 上安装')
    pdf.body('部署完成并拿到网址后，拿起你的 iPhone / iPad，按下面步骤操作：')
    pdf.step(1, '用 Safari 打开网址',
             '在 iPhone/iPad 上打开 Safari 浏览器（注意：必须是 Safari，不能用微信内嵌浏览器或 Chrome），在地址栏输入第 1 步得到的网址并回车。')
    pdf.step(2, '点击分享按钮',
             '页面加载后，点击屏幕底部的「分享」按钮（方框加向上箭头的图标）。')
    pdf.step(3, '选择「添加到主屏幕」',
             '在弹出的菜单中向下滑动，找到并点击「添加到主屏幕」（Add to Home Screen）。')
    pdf.step(4, '确认添加',
             '在预览界面可修改名称（默认「英文阅读」），点击右上角「添加」。')
    pdf.step(5, '开始使用',
             '回到主屏幕即可看到「英文阅读」图标，点击即可像原生 App 一样全屏运行。')
    pdf.note('首次打开时请保持联网，让 App 完成资源与词典的缓存；缓存完成后即可断网使用。', 'ok')

    # ============ 五、使用方法 ============
    pdf.section('五', '第 3 步：使用方法')
    pdf.sub('导入 PDF')
    pdf.body('打开 App 后，点击右上角「导入 PDF」按钮，从系统文件选择器（文件 App / iCloud Drive / 微信文件等）中挑选英文 PDF，即可开始阅读。')
    pdf.sub('查词（核心功能）')
    pdf.bullet('长按（手指按住约半秒）文章中的任意英文单词；')
    pdf.bullet('稍等会弹出一个浮窗，显示该单词、音标、中文释义，并自动朗读；')
    pdf.bullet('点击浮窗上的喇叭图标可再次朗读；')
    pdf.bullet('点击「☆ 收藏」可把单词加入生词本。')
    pdf.sub('生词本')
    pdf.body('点击顶栏右侧的书本图标，可打开生词本，查看、朗读或删除已收藏的单词。')

    # ============ 六、FAQ ============
    pdf.section('六', '常见问题（FAQ）')
    pdf.qa('选中单词没反应，或出现乱码？',
           '这是 PDF 文件本身的「文字层」问题。扫描件/图片型 PDF 没有文字层；某些特殊工具生成的双语 PDF 文字层编码损坏，都会导致无法选词。'
           '请换用正规导出的英文 PDF（Word/WPS/出版社电子书）。可先用附带的 demo.pdf 验证功能是否正常。')
    pdf.qa('离线是怎么工作的？',
           '首次联网打开时，App 会通过 Service Worker 把界面、PDF 解析库、词典等资源缓存到本地。之后即使断网，只要不清理 Safari 缓存，仍可正常使用。')
    pdf.qa('点喇叭没有声音？',
           '请确认手机未处于静音、音量已调大；在 iOS「设置 → 辅助功能 → 朗读内容」中确认已安装英文语音。先点一下按钮再试一次。')
    pdf.qa('查不到某个单词？',
           '内置词典收录约 9 万常见词条。若显示「该词未收录」，说明是较生僻的词，但仍可点喇叭听发音。')
    pdf.qa('想更新词典或更换图标？',
           '词典由 convert_dict.py 从 ECDICT 转换而来，可修改其中 FRQ_MAX / BNC_MAX 阈值后重新运行 python convert_dict.py；图标可修改 gen_icons.py 后重新运行。改完重新部署即可。')

    # ============ 七、进阶 ============
    pdf.section('七', '进阶：想做成真正的原生 App？')
    pdf.body('本手册介绍的是 PWA（网页 App），已能满足日常阅读与查词需求，无需苹果开发者账号。若将来想上架 App Store 的原生 App，需要：')
    pdf.bullet('一台 Mac（安装 Xcode），或使用云端构建服务（如 Expo EAS Build）；')
    pdf.bullet('一个 Apple 开发者账号（99 美元 / 年）；')
    pdf.bullet('把本项目的核心思路迁移到 SwiftUI + PDFKit + AVSpeechSynthesizer + 本地词典。')
    pdf.ln(2)
    pdf.body('当前方案已具备与原生 App 同等的核心能力：PDF 阅读、长按选词、发音、音标、中文释义、离线、生词本。', size=10)

    pdf.output('安装使用手册.pdf')
    print('已生成 安装使用手册.pdf')


if __name__ == '__main__':
    build()
