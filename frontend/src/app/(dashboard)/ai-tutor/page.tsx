'use client';

import * as React from 'react';
import { useEffect, useState, ref } from 'react';
import { Bot, Send, Image, FileText, Maximize, Minimize, MessageCircle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { ScrollArea } from '@/components/ui/scroll-area';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  createdAt: string;
  images?: any[];
}

export default function AITutorPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [mode, setMode] = useState('ASK');
  const [visionCapable, setVisionCapable] = useState<boolean | null>(null);

  useEffect(() => {
    // Check vision capabilities
    fetch('/api/v1/ai-tutor/vision-capabilities')
      .then((r) => r.json())
      .then((data) => setVisionCapable(data.supports_vision))
      .catch(() => setVisionCapable(false));

    // Create a conversation
    fetch('/api/v1/ai-tutor/conversations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode: 'ASK', context: {}, title: 'Tutoring Session' }),
    })
      .then((r) => r.json())
      .then((data) => setConversationId(data.id))
      .catch((e) => console.error('Failed to create conversation', e));
  }, []);

  const sendMessage = async () => {
    if (!input.trim() || !conversationId) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      createdAt: new Date().toISOString(),
    };
    setMessages([...messages, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const res = await fetch(`/api/v1/ai-tutor/conversations/${conversationId}/messages/sync`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: input, mode }),
      });
      const data = await res.json();
      if (data.assistant_message) {
        setMessages([...messages, userMessage, {
          id: data.assistant_message.id,
          role: 'assistant',
          content: data.assistant_message.content,
          createdAt: new Date().toISOString(),
        }]);
      }
    } catch (e) {
      console.error('Failed to send message', e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-6 h-[calc(100vh-200px)] flex flex-col">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">AI Tutor</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Ask questions about CBSE Class XI subjects
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant={visionCapable === true ? 'default' : 'secondary'}>
            {visionCapable === true ? 'Vision Enabled' : 'Text Mode'}
          </Badge>
          <Select value={mode} onValueChange={setMode} className="w-48">
            <SelectTrigger>
              <SelectValue placeholder={mode} />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="TEACH">Teach</SelectItem>
              <SelectItem value="ASK">Ask Question</SelectItem>
              <SelectItem value="HINT">Get Hint</SelectItem>
              <SelectItem value="PRACTICE">Practice</SelectItem>
              <SelectItem value="EXAM_MENTOR">Exam Mentor</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="flex-1 flex flex-col">
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-12">
              <MessageCircle className="h-12 w-12 text-muted-foreground mx-auto mb-3 opacity-50" />
              <p className="text-body-md text-muted-foreground">Start a conversation with your AI tutor</p>
            </div>
          )}
          {messages.map((msg) => (
            <div key={msg.id} className={`flex flex-col gap-2 ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
              <Card className={`${msg.role === 'user' ? 'bg-primary text-primary-foreground' : 'bg-muted border-border'} w-full max-w-[90%]`}>
                <CardContent className="p-4">
                  <p className="text-body-sm">{msg.content}</p>
                  <p className="text-caption text-muted-foreground mt-2 text-right">{new Date(msg.createdAt).toLocaleTimeString()}</p>
                </CardContent>
              </Card>
            </div>
          ))}
          {loading && (
            <div className="flex items-start gap-2">
              <div className="h-8 w-8 rounded-full bg-primary animate-pulse" />
              <div className="bg-muted rounded-lg p-4 w-full h-24 animate-pulse" />
            </div>
          )}
        </div>
        <Separator />
        <div className="p-4 bg-background border-t border-border">
          <div className="flex items-center gap-2">
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && sendMessage()}
              placeholder="Ask your tutor about any subject..."
              className="flex-1"
            />
            <Button onClick={sendMessage} disabled={loading || !input.trim()} className="h-11 w-11 p-0">
              {loading ? <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" /> : <Send className="h-4 w-4" />}
            </Button>
          </div>
          <p className="text-caption text-muted-foreground mt-2">
            Your tutor adapts to CBSE Class XI level. Upload images of textbook questions for visual help.
          </p>
        </div>
      </div>
    </div>
  );
}
