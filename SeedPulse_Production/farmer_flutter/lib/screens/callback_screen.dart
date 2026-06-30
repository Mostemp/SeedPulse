import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../core/constants.dart';

class CallbackScreen extends StatefulWidget {
  final String farmerPhone;
  final String language;

  const CallbackScreen({
    super.key,
    required this.farmerPhone,
    required this.language,
  });

  @override
  State<CallbackScreen> createState() => _CallbackScreenState();
}

class _CallbackScreenState extends State<CallbackScreen> {
  final _formKey = GlobalKey<FormState>();
  final _detailsController = TextEditingController();

  String _selectedCategory = 'General Inquiry';
  bool _isSubmitting = false;

  final Map<String, List<String>> _categoriesMap = {
    'ENG': ['General Inquiry', 'Germination Failure', 'Disease Outbreak', 'Feedback'],
    'SHO': ['Mibvunzo Yakawandisa', 'Mbeu isina kumera', 'Zvirwere mumunda', 'Kupa Mafungiro'],
    'NDE': ['Imibuzo Enengi', 'Imbeu engamelanga', 'Izilwanyana emasimini', 'Ukubuyisela Umbono']
  };

  final Map<String, Map<String, String>> _screenText = {
    'ENG': {
      'title': 'Agronomist Callback',
      'intro': 'Request an expert Extension Officer to call you. Please select your category and briefly describe your issue.',
      'label_cat': 'Select Category',
      'label_det': 'Detailed Description of Issue',
      'btn_sub': 'Submit Call Request',
      'success_title': 'Request Submitted!',
      'success_msg': 'Your callback request has been logged. An agronomist will contact you shortly.'
    },
    'SHO': {
      'title': 'Kumbira Kufonerwa',
      'intro': 'Kumbirai Nyanzvi yeSeed Co kuti ikufonerai. Ndapota sarudzai chikamu chemubvunzo wenyu zvakare tsanangurai zvishoma.',
      'label_cat': 'Sarudzai Chikamu',
      'label_det': 'Tsananguro Yakazara yeDambudziko',
      'btn_sub': 'Tumira Chikumbiro',
      'success_title': 'Chikumbiro Chatumirwa!',
      'success_msg': 'Chikumbiro chenyu chanyorwa. Mumiriri weSeed Co achakufonerai munguva pfupi.'
    },
    'NDE': {
      'title': 'Cela Ucingo',
      'intro': 'Cela ingcweti yeSeed Co ukuthi ikufonele. Ndapota khetha uhlobo lombuzo wakho njalo uchaze kancane inkinga yakho.',
      'label_cat': 'Khetha Uhlobo',
      'label_det': 'Uhlaziyo Lwenkinga Yakho',
      'btn_sub': 'Thumela Isicelo',
      'success_title': 'Isicelo Sithunyelwe!',
      'success_msg': 'Isicelo sakho sesibhaliwe. Umlondolozi wezokulima uzakufonela masinyane.'
    }
  };

  @override
  void initState() {
    super.initState();
    final categories = _categoriesMap[widget.language] ?? _categoriesMap['ENG']!;
    _selectedCategory = categories.first;
  }

  void _submitCallback() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _isSubmitting = true);

    try {
      final res = await ApiService.submitCallbackRequest(
        phone: widget.farmerPhone,
        category: _selectedCategory,
        details: _detailsController.text.trim(),
      );

      setState(() => _isSubmitting = false);

      if (res['success'] == true) {
        _showSuccessDialog();
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(res['message'] ?? 'Failed to submit callback.')),
        );
      }
    } catch (e) {
      setState(() => _isSubmitting = false);
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Network error. Check connection.')),
      );
    }
  }

  void _showSuccessDialog() {
    final t = _screenText[widget.language] ?? _screenText['ENG']!;
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Row(
            children: [
              const Icon(Icons.check_circle, color: Color(0xFF10B981)),
              const SizedBox(width: 8),
              Text(t['success_title']!),
            ],
          ),
          content: Text(t['success_msg']!),
          actions: [
            TextButton(
              child: const Text('Dismiss'),
              onPressed: () {
                Navigator.pop(context); // Close dialog
                Navigator.pop(context); // Return to home
              },
            ),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final t = _screenText[widget.language] ?? _screenText['ENG']!;
    final categories = _categoriesMap[widget.language] ?? _categoriesMap['ENG']!;

    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF111827),
        title: Text(t['title']!),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                t['intro']!,
                style: const TextStyle(fontSize: 13, color: Color(0xFF94A3B8), height: 1.4),
              ),
              const SizedBox(height: 24),
              DropdownButtonFormField<String>(
                value: _selectedCategory,
                decoration: InputDecoration(
                  labelText: t['label_cat'],
                  border: const OutlineInputBorder(),
                  prefixIcon: const Icon(Icons.category),
                ),
                items: categories.map((cat) {
                  return DropdownMenuItem(value: cat, child: Text(cat));
                }).toList(),
                onChanged: (val) => setState(() => _selectedCategory = val!),
              ),
              const SizedBox(height: 16),
              TextFormField(
                controller: _detailsController,
                maxLines: 4,
                decoration: InputDecoration(
                  labelText: t['label_det'],
                  alignLabelWithHint: true,
                  border: const OutlineInputBorder(),
                  prefixIcon: const Padding(
                    padding: EdgeInsets.only(bottom: 50.0),
                    child: Icon(Icons.description),
                  ),
                ),
                validator: (val) => val == null || val.isEmpty ? 'Required' : null,
              ),
              const Spacer(),
              ElevatedButton(
                onPressed: _isSubmitting ? null : _submitCallback,
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppConstants.primaryGreen,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
                child: _isSubmitting
                    ? const SizedBox(width: 24, height: 24, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                    : Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          const Icon(Icons.headset_mic),
                          const SizedBox(width: 8),
                          Text(t['btn_sub']!, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                        ],
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
