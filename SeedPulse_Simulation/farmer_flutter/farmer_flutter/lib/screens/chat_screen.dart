import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../core/constants.dart';

class ChatScreen extends StatefulWidget {
  final String farmerPhone;
  final String? plantedVariety;
  final String language;

  const ChatScreen({
    super.key,
    required this.farmerPhone,
    this.plantedVariety,
    required this.language,
  });

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final _inputController = TextEditingController();
  final List<Map<String, dynamic>> _messages = [];
  final ScrollController _scrollController = ScrollController();
  bool _isTyping = false;

  final Map<String, String> _welcomeMsgs = {
    'ENG': "Hello! Ask me any agronomic questions regarding your crop or seed variety.",
    'SHO': "Kwaziwai! Bvunzai mibvunzo yose nezvekudyara, fotereza, kana zvipfukuto zvembeu dzenyu.",
    'NDE': "Sabona! Buza chero imibuzo mayelana lokugubhela, umquba loba izilwanyana zezilimo zakho."
  };

  @override
  void initState() {
    super.initState();
    _initializeWelcomeMessage();
  }

  void _initializeWelcomeMessage() {
    String welcome = _welcomeMsgs[widget.language] ?? _welcomeMsgs['ENG']!;
    if (widget.plantedVariety != null) {
      if (widget.language == 'SHO') {
        welcome += " Ndinoona kuti makadyara **${widget.plantedVariety}**. Ndingakubatsirai nei?";
      } else if (widget.language == 'NDE') {
        welcome += " Ngibona ukuthi ugubhele **${widget.plantedVariety}**. Ngingakusiza ngani?";
      } else {
        welcome += " I see you have planted **${widget.plantedVariety}**. How can I help you today?";
      }
    }
    _messages.add({'text': welcome, 'isBot': true});
  }

  void _sendMessage() async {
    final query = _inputController.text.trim();
    if (query.isEmpty) return;

    _inputController.clear();
    setState(() {
      _messages.add({'text': query, 'isBot': false});
      _isTyping = true;
    });
    _scrollToBottom();

    try {
      final response = await ApiService.chatWithAdvisor(
        query,
        widget.farmerPhone,
        widget.plantedVariety,
      );

      setState(() {
        _isTyping = false;
        _messages.add({'text': response, 'isBot': true});
      });
      _scrollToBottom();
    } catch (e) {
      setState(() {
        _isTyping = false;
        _messages.add({
          'text': widget.language == 'SHO' 
              ? 'Kukanganisa: Handina kukwanisa kubatana neAI.'
              : widget.language == 'NDE'
                  ? 'Inkinga: Ngihlutshwa ukuxhumana lo AI.'
                  : 'Connection error: Could not reach advisory services.',
          'isBot': true
        });
      });
      _scrollToBottom();
    }
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final copy = AppConstants.localizedText[widget.language] ?? AppConstants.localizedText['ENG']!;
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF111827),
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(copy['menu_chat']!, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            Text(copy['menu_chat_sub']!, style: const TextStyle(fontSize: 11, color: Color(0xFF94A3B8))),
          ],
        ),
        actions: [
          Container(
            margin: const EdgeInsets.only(right: 16),
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: Colors.green.withOpacity(0.2),
              borderRadius: BorderRadius.circular(12),
            ),
            child: const Text(
              'Online',
              style: TextStyle(color: Colors.green, fontSize: 10, fontWeight: FontWeight.bold),
            ),
          )
        ],
      ),
      body: Container(
        color: const Color(0xFF0B0F19),
        child: Column(
          children: [
            Expanded(
              child: ListView.builder(
                controller: _scrollController,
                padding: const EdgeInsets.all(16),
                itemCount: _messages.length + (_isTyping ? 1 : 0),
                itemBuilder: (context, index) {
                  if (index == _messages.length && _isTyping) {
                    return _buildChatBubble('Thinking...', true);
                  }
                  final msg = _messages[index];
                  return _buildChatBubble(msg['text'], msg['isBot']);
                },
              ),
            ),
            _buildInputArea(copy['placeholder_query']!),
          ],
        ),
      ),
    );
  }

  Widget _buildChatBubble(String text, bool isBot) {
    return Align(
      alignment: isBot ? Alignment.centerLeft : Alignment.centerRight,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 4),
        padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 14),
        decoration: BoxDecoration(
          color: isBot ? const Color(0xFF1E293B) : AppConstants.primaryGreen,
          borderRadius: BorderRadius.only(
            topLeft: const Radius.circular(12),
            topRight: const Radius.circular(12),
            bottomLeft: Radius.circular(isBot ? 2 : 12),
            bottomRight: Radius.circular(isBot ? 12 : 2),
          ),
        ),
        constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.75),
        child: Text(
          text,
          style: TextStyle(
            color: isBot ? const Color(0xFFF8FAFC) : Colors.white,
            fontSize: 14,
            height: 1.4,
          ),
        ),
      ),
    );
  }

  Widget _buildInputArea(String placeholder) {
    return Container(
      padding: const EdgeInsets.all(8),
      color: const Color(0xFF111827),
      child: SafeArea(
        child: Row(
          children: [
            Expanded(
              child: TextField(
                controller: _inputController,
                decoration: InputDecoration(
                  hintText: placeholder,
                  hintStyle: const TextStyle(color: Color(0xFF475569), fontSize: 13),
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                  filled: true,
                  fillColor: AppConstants.cardDark,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(24),
                    borderSide: BorderSide.none,
                  ),
                ),
                onSubmitted: (_) => _sendMessage(),
              ),
            ),
            const SizedBox(width: 8),
            CircleAvatar(
              backgroundColor: AppConstants.primaryGreen,
              child: IconButton(
                icon: const Icon(Icons.send, color: Colors.white, size: 18),
                onPressed: _sendMessage,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
