import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../core/constants.dart';
import 'chat_screen.dart';
import 'order_screen.dart';
import 'prices_screen.dart';
import 'callback_screen.dart';

class HomeScreen extends StatelessWidget {
  final String farmerName;
  final String farmerPhone;
  final String? plantedVariety;
  final String location;

  const HomeScreen({
    super.key,
    required this.farmerName,
    required this.farmerPhone,
    this.plantedVariety,
    required this.location,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final auth = Provider.of<AuthProvider>(context);
    final copy = AppConstants.localizedText[auth.language] ?? AppConstants.localizedText['ENG']!;

    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF111827),
        automaticallyImplyLeading: false,
        title: Row(
          children: [
            const CircleAvatar(
              backgroundColor: AppConstants.cardDark,
              child: Icon(Icons.person, color: AppConstants.primaryGreen),
            ),
            const SizedBox(width: 12),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  farmerName,
                  style: const TextStyle(fontSize: 14, fontWeight: FontWeight.bold, color: Colors.white),
                ),
                Text(
                  farmerPhone,
                  style: const TextStyle(fontSize: 11, color: Color(0xFF94A3B8)),
                ),
              ],
            )
          ],
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout_rounded, color: Colors.redAccent),
            onPressed: () {
              auth.logout();
            },
          )
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Localized Crop Status Card
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF065F46), Color(0xFF022C22)],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                borderRadius: BorderRadius.circular(16),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.3),
                    blurRadius: 6,
                    offset: const Offset(0, 4),
                  )
                ],
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.between,
                children: [
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        copy['label_variety']!.toUpperCase(),
                        style: const TextStyle(color: Color(0xFF34D399), fontSize: 10, fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        plantedVariety ?? 'Browsing',
                        style: const TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.extrabold),
                      ),
                      const SizedBox(height: 6),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                        decoration: BoxDecoration(
                          color: Colors.white.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(4),
                        ),
                        child: Text(
                          'Zimbabwe, $location District',
                          style: const TextStyle(color: Colors.white, fontSize: 10),
                        ),
                      )
                    ],
                  ),
                  const Column(
                    children: [
                      Icon(Icons.wb_cloudy_rounded, color: AppConstants.secondaryYellow, size: 36),
                      SizedBox(height: 4),
                      Text('28°C', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
                    ],
                  )
                ],
              ),
            ),
            const SizedBox(height: 20),
            
            // Localized Actions Grid (Now 2x2 grid to accommodate Callbacks Queue)
            Expanded(
              child: GridView.count(
                crossAxisCount: 2,
                crossAxisSpacing: 12,
                mainAxisSpacing: 12,
                childAspectRatio: 1.25,
                children: [
                  _MenuCard(
                    title: copy['menu_chat']!,
                    subtitle: copy['menu_chat_sub']!,
                    icon: Icons.smart_toy_rounded,
                    color: const Color(0xFF8B5CF6),
                    onTap: () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => ChatScreen(
                          farmerPhone: farmerPhone,
                          plantedVariety: plantedVariety,
                          language: auth.language,
                        ),
                      ),
                    ),
                  ),
                  _MenuCard(
                    title: copy['menu_order']!,
                    subtitle: copy['menu_order_sub']!,
                    icon: Icons.shopping_basket_rounded,
                    color: AppConstants.primaryGreen,
                    onTap: () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => OrderScreen(
                          farmerPhone: farmerPhone,
                        ),
                      ),
                    ),
                  ),
                  _MenuCard(
                    title: copy['menu_prices']!,
                    subtitle: copy['menu_prices_sub']!,
                    icon: Icons.trending_up_rounded,
                    color: AppConstants.secondaryYellow,
                    onTap: () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => const PricesScreen(),
                      ),
                    ),
                  ),
                  _MenuCard(
                    title: copy['menu_callback']!,
                    subtitle: copy['menu_callback_sub']!,
                    icon: Icons.headset_mic_rounded,
                    color: AppConstants.accentPurple,
                    onTap: () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => CallbackScreen(
                          farmerPhone: farmerPhone,
                          language: auth.language,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),

            // Seed Co Bulletin card
            Text(
              copy['label_bulletin']!,
              style: const TextStyle(color: Color(0xFF94A3B8), fontSize: 11, fontWeight: FontWeight.bold, letterSpacing: 1),
            ),
            const SizedBox(height: 8),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppConstants.cardDark,
                border: const Border(left: BorderSide(color: AppConstants.secondaryYellow, width: 3)),
                borderRadius: BorderRadius.circular(8),
              ),
              child: const Text(
                'Early planting warning: High probability of dry spelling in mid-November. Consider early-maturing varieties like SC608 or SC513.',
                style: TextStyle(fontSize: 12, height: 1.4, color: Colors.white75),
              ),
            )
          ],
        ),
      ),
    );
  }
}

class _MenuCard extends StatelessWidget {
  final String title;
  final String subtitle;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;

  const _MenuCard({
    required this.title,
    required this.subtitle,
    required this.icon,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
        decoration: BoxDecoration(
          color: AppConstants.cardDark,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: const Color(0xFF334155)),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 32,
              height: 32,
              decoration: BoxDecoration(
                color: color.withOpacity(0.15),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, color: color, size: 18),
            ),
            const SizedBox(height: 8),
            Text(
              title,
              textAlign: TextAlign.center,
              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 12, color: Colors.white),
            ),
            const SizedBox(height: 2),
            Text(
              subtitle,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 9, color: Color(0xFF94A3B8)),
            ),
          ],
        ),
      ),
    );
  }
}
