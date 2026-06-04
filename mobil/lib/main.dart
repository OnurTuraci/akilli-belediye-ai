import 'package:flutter/material.dart';

void main() {
  runApp(const AkilliBelediyeApp());
}

// ---- RENK PALETİ ----
const Color primaryColor = Color(0xFF1E3A5F);
const Color accentColor = Color(0xFF8B2520);
const Color successColor = Color(0xFF2B7A4B);
const Color bgColor = Color(0xFFF8F9FA);
const Color darkPanelColor = Color(0xFF0B1A2E);

class AkilliBelediyeApp extends StatelessWidget {
  const AkilliBelediyeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'AkıllıBelediye AI',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        scaffoldBackgroundColor: bgColor,
        primaryColor: primaryColor,
        fontFamily: 'Inter', // Pubspec.yaml'da font ekli değilse varsayılanı kullanır
        appBarTheme: const AppBarTheme(
          backgroundColor: primaryColor,
          elevation: 0,
          centerTitle: true,
          titleTextStyle: TextStyle(
            fontFamily: 'Montserrat',
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
      ),
      home: const MainNavigationScreen(),
    );
  }
}

// ---- ANA NAVİGASYON (BOTTOM NAV) ----
class MainNavigationScreen extends StatefulWidget {
  const MainNavigationScreen({super.key});

  @override
  State<MainNavigationScreen> createState() => _MainNavigationScreenState();
}

class _MainNavigationScreenState extends State<MainNavigationScreen> {
  int _currentIndex = 0;

  final List<Widget> _pages = [
    const SikayetSayfasi(),
    const PanelSayfasi(),
    const CozumlerSayfasi(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('🏛️ AkıllıBelediye '),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [accentColor, Color(0xFF5C1815)],
                ),
                borderRadius: BorderRadius.circular(6),
              ),
              child: const Text('AI', style: TextStyle(fontSize: 12)),
            )
          ],
        ),
      ),
      body: _pages[_currentIndex],
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (index) => setState(() => _currentIndex = index),
        selectedItemColor: accentColor,
        unselectedItemColor: Colors.grey,
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.edit_document), label: 'Şikayet'),
          BottomNavigationBarItem(icon: Icon(Icons.dashboard), label: 'Panel'),
          BottomNavigationBarItem(icon: Icon(Icons.check_circle), label: 'Çözümler'),
        ],
      ),
    );
  }
}

// ---- 1. SEKME: ŞİKAYET FORMU (VATANDAŞ PORTALI) ----
class SikayetSayfasi extends StatefulWidget {
  const SikayetSayfasi({super.key});

  @override
  State<SikayetSayfasi> createState() => _SikayetSayfasiState();
}

class _SikayetSayfasiState extends State<SikayetSayfasi> {
  bool _isAnalyzing = false;
  bool _showResult = false;
  final TextEditingController _konumController = TextEditingController();
  final TextEditingController _sikayetController = TextEditingController();

  void _analyzeComplaint() async {
    if (_konumController.text.isEmpty || _sikayetController.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('❌ Lütfen konum ve şikayet alanlarını doldurun.'), backgroundColor: accentColor),
      );
      return;
    }

    setState(() {
      _isAnalyzing = true;
      _showResult = false;
    });

    // AI API İsteği Simülasyonu
    await Future.delayed(const Duration(seconds: 2));

    setState(() {
      _isAnalyzing = false;
      _showResult = true;
    });

    if(mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('✅ Şikayetiniz AI tarafından başarıyla analiz edildi!'), backgroundColor: successColor),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Vatandaş Portalı',
            style: TextStyle(color: accentColor, fontWeight: FontWeight.bold, letterSpacing: 2, fontSize: 12),
          ),
          const SizedBox(height: 8),
          const Text(
            'Şehrinizi Birlikte\nİnşa Edelim',
            style: TextStyle(fontSize: 28, fontWeight: FontWeight.w800, color: primaryColor, fontFamily: 'Montserrat'),
          ),
          const SizedBox(height: 24),
          
          // Form Kartı
          Container(
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(16),
              boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.05), blurRadius: 20, offset: const Offset(0, 5))],
              border: Border.all(color: Colors.grey.shade200),
            ),
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                  decoration: BoxDecoration(
                    color: successColor.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(6),
                    border: Border.all(color: successColor.withOpacity(0.3)),
                  ),
                  child: const Text('🤖 AI Analiz Aktif', style: TextStyle(color: successColor, fontSize: 12, fontWeight: FontWeight.bold)),
                ),
                const SizedBox(height: 20),
                const Text('Konum', style: TextStyle(fontWeight: FontWeight.bold, color: primaryColor)),
                const SizedBox(height: 8),
                TextField(
                  controller: _konumController,
                  decoration: InputDecoration(
                    hintText: '📍 Yakutiye, Cumhuriyet Cad...',
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                    contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                  ),
                ),
                const SizedBox(height: 16),
                const Text('Şikayetiniz', style: TextStyle(fontWeight: FontWeight.bold, color: primaryColor)),
                const SizedBox(height: 8),
                TextField(
                  controller: _sikayetController,
                  maxLines: 4,
                  decoration: InputDecoration(
                    hintText: 'Şikayetinizi detaylı olarak buraya yazın...',
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                  ),
                ),
                const SizedBox(height: 16),
                
                // Fotoğraf Yükleme Alanı
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(24),
                  decoration: BoxDecoration(
                    color: bgColor,
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: Colors.grey.shade300, style: BorderStyle.solid),
                  ),
                  child: const Column(
                    children: [
                      Icon(Icons.camera_alt, color: Colors.grey, size: 32),
                      SizedBox(height: 8),
                      Text('Fotoğraf Yükle', style: TextStyle(fontWeight: FontWeight.bold)),
                    ],
                  ),
                ),
                const SizedBox(height: 24),
                
                SizedBox(
                  width: double.infinity,
                  height: 50,
                  child: ElevatedButton.icon(
                    style: ElevatedButton.styleFrom(
                      backgroundColor: primaryColor,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                    ),
                    onPressed: _isAnalyzing ? null : _analyzeComplaint,
                    icon: _isAnalyzing 
                      ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                      : const Icon(Icons.auto_awesome),
                    label: Text(_isAnalyzing ? 'Analiz Ediliyor...' : 'Gönder ve Analiz Et', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                  ),
                ),

                // Sonuç Kutusu
                if (_showResult) ...[
                  const SizedBox(height: 20),
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: successColor.withOpacity(0.05),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: successColor.withOpacity(0.2)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('🔍 AI Analiz Sonucu', style: TextStyle(color: successColor, fontWeight: FontWeight.bold)),
                        const SizedBox(height: 8),
                        const Text('Kategori: Altyapı & Yol\nÖncelik: Yüksek\nYönlendirilen Birim: Fen İşleri', style: TextStyle(fontSize: 13, height: 1.5)),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            _buildTag('#yol'),
                            const SizedBox(width: 8),
                            _buildTag('#acil'),
                          ],
                        )
                      ],
                    ),
                  )
                ]
              ],
            ),
          )
        ],
      ),
    );
  }

  Widget _buildTag(String text) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: primaryColor.withOpacity(0.1),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Text(text, style: const TextStyle(color: primaryColor, fontSize: 12)),
    );
  }
}

// ---- 2. SEKME: YÖNETİM PANELİ ----
class PanelSayfasi extends StatelessWidget {
  const PanelSayfasi({super.key});

  @override
  Widget build(BuildContext context) {
    final List<Map<String, dynamic>> complaints = [
      {'subject': 'Bozuk kaldırım taşları', 'location': 'Yakutiye, Cumhuriyet Cad.', 'status': 'Beklemede', 'score': 92, 'color': accentColor},
      {'subject': 'Park aydınlatması arızası', 'location': 'Palandöken Kent Ormanı', 'status': 'İşlemde', 'score': 75, 'color': Colors.orange},
      {'subject': 'Su borusu patlağı', 'location': 'Yoncalık Mah.', 'status': 'Beklemede', 'score': 96, 'color': accentColor},
      {'subject': 'Çöp konteyneri taşıyor', 'location': 'Yıldızkent', 'status': 'Çözüldü', 'score': 45, 'color': successColor},
    ];

    return Container(
      color: darkPanelColor,
      child: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          const Text('Yönetim Paneli', style: TextStyle(color: successColor, fontWeight: FontWeight.bold, letterSpacing: 2, fontSize: 12)),
          const SizedBox(height: 8),
          const Text('Belediye Kontrol Merkezi', style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.white)),
          const SizedBox(height: 20),

          // İstatistik Kartları (Grid formatı)
          Row(
            children: [
              _buildStatCard('247', 'Bekleyen', Icons.pending_actions, Colors.orange),
              const SizedBox(width: 16),
              _buildStatCard('89', 'İşlemde', Icons.engineering, Colors.blue),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              _buildStatCard('1.204', 'Çözülen', Icons.check_circle, successColor),
              const SizedBox(width: 16),
              _buildStatCard('4.2s', 'AI Yanıtı', Icons.bolt, Colors.amber),
            ],
          ),
          const SizedBox(height: 30),

          const Text('📋 Aktif Şikayet Listesi', style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.bold)),
          const SizedBox(height: 16),

          // Liste
          ...complaints.map((c) => Container(
            margin: const EdgeInsets.only(bottom: 12),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.05),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.white.withOpacity(0.1)),
            ),
            child: ListTile(
              contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              title: Text(c['subject'], style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
              subtitle: Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Text('📍 ${c['location']}\nAI Skoru: ${c['score']}', style: TextStyle(color: Colors.white.withOpacity(0.6))),
              ),
              trailing: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Container(
                    width: 12, height: 12,
                    decoration: BoxDecoration(color: c['color'], shape: BoxShape.circle),
                  ),
                  const SizedBox(height: 6),
                  Text(c['status'], style: TextStyle(color: c['color'], fontSize: 12, fontWeight: FontWeight.bold)),
                ],
              ),
            ),
          ))
        ],
      ),
    );
  }

  Widget _buildStatCard(String num, String label, IconData icon, Color color) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Colors.white.withOpacity(0.05),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: Colors.white.withOpacity(0.1)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: color),
            const SizedBox(height: 12),
            Text(num, style: const TextStyle(fontSize: 28, fontWeight: FontWeight.bold, color: Colors.white)),
            Text(label, style: TextStyle(color: Colors.white.withOpacity(0.5), fontSize: 13)),
          ],
        ),
      ),
    );
  }
}

// ---- 3. SEKME: ÇÖZÜMLER (BAŞARI HİKAYELERİ) ----
class CozumlerSayfasi extends StatelessWidget {
  const CozumlerSayfasi({super.key});

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        const Text('Başarı Hikayeleri', style: TextStyle(color: accentColor, fontWeight: FontWeight.bold, letterSpacing: 2, fontSize: 12)),
        const SizedBox(height: 8),
        const Text('Çözüme Ulaşan\nŞikayetler', style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold, color: primaryColor)),
        const SizedBox(height: 20),

        _buildSolutionCard('🛣️', 'Yol & Altyapı', 'Çökmüş Yol Onarıldı', 'AI sistemi yüksek trafik yoğunluğunu tespit ederek acil öncelik verdi. 48 saatte çözüldü.'),
        _buildSolutionCard('💡', 'Aydınlatma', 'Park Aydınlatması Yenilendi', 'Farklı şikayetler AI tarafından birleştirildi ve tek seferde müdahale edildi.'),
        _buildSolutionCard('💧', 'Su & Kanalizasyon', 'Patlak Boru Giderildi', 'Fotoğraf analizi ile sızıntının kritik olduğu belirlendi. 6 saat içinde çözüldü.'),
      ],
    );
  }

  Widget _buildSolutionCard(String emoji, String category, String title, String desc) {
    return Card(
      margin: const EdgeInsets.only(bottom: 20),
      elevation: 4,
      shadowColor: Colors.black12,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            height: 120,
            width: double.infinity,
            decoration: const BoxDecoration(
              color: Color(0xFFF0F4FF),
              borderRadius: BorderRadius.vertical(top: Radius.circular(12)),
            ),
            child: Center(child: Text(emoji, style: const TextStyle(fontSize: 48))),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(category.toUpperCase(), style: const TextStyle(color: accentColor, fontSize: 10, fontWeight: FontWeight.bold, letterSpacing: 1)),
                const SizedBox(height: 8),
                Text(title, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: primaryColor)),
                const SizedBox(height: 8),
                Text(desc, style: const TextStyle(color: Colors.grey, fontSize: 13, height: 1.5)),
                const SizedBox(height: 16),
                Row(
                  children: [
                    const Icon(Icons.check_circle, color: successColor, size: 16),
                    const SizedBox(width: 4),
                    const Text('Çözüldü', style: TextStyle(color: successColor, fontWeight: FontWeight.bold, fontSize: 12)),
                    const Spacer(),
                    Text('Sistem Kaydı', style: TextStyle(color: Colors.grey.shade400, fontSize: 11)),
                  ],
                )
              ],
            ),
          )
        ],
      ),
    );
  }
}