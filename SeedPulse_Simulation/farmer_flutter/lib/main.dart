import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'providers/auth_provider.dart';
import 'screens/registration_screen.dart';
import 'screens/home_screen.dart';
import 'core/constants.dart';

void main() {
  runApp(
    ChangeNotifierProvider(
      create: (_) => AuthProvider(),
      child: const SeedPulseApp(),
    ),
  );
}

class SeedPulseApp extends StatelessWidget {
  const SeedPulseApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'SeedPulse Farmer Portal',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: AppConstants.primaryGreen,
          primary: AppConstants.primaryGreen,
          secondary: AppConstants.secondaryYellow,
          background: AppConstants.bgDark,
          surface: AppConstants.cardDark,
          brightness: Brightness.dark,
        ),
        textTheme: const TextTheme(
          headlineMedium: TextStyle(fontFamily: 'Outfit', fontWeight: FontWeight.bold, color: Colors.white),
          titleLarge: TextStyle(fontFamily: 'Outfit', fontWeight: FontWeight.w600, color: Colors.white),
          bodyMedium: TextStyle(fontFamily: 'Plus Jakarta Sans', color: Color(0xFFF8FAFC)),
        ),
      ),
      home: Consumer<AuthProvider>(
        builder: (context, auth, _) {
          if (auth.isAuthenticated) {
            return HomeScreen(
              farmerName: auth.name,
              farmerPhone: auth.phone,
              plantedVariety: auth.seedVariety,
              location: auth.location,
            );
          }
          return const RegistrationScreen();
        },
      ),
    );
  }
}
