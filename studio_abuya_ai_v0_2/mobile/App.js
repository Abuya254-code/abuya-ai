
import React, { useState } from "react";
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  SafeAreaView
} from "react-native";

const models = [
  ["Nexus L", "Language"],
  ["Nexus I", "Image"],
  ["Nexus V", "Voice"],
  ["Nexus X", "Video"],
  ["Nexus M", "Music"]
];

export default function App() {
  const [selected, setSelected] = useState("Nexus L");
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([
    {
      from: "Abuya AI",
      text: "Welcome to Studio Abuya AI. I am your AI assistant prototype."
    }
  ]);

  function sendMessage() {
    if (!message.trim()) return;

    const userMessage = message.trim();
    setMessages(old => [
      ...old,
      { from: "You", text: userMessage },
      {
        from: "Abuya AI",
        text: "Your message was received. The Abuya Nexus language engine is still under development."
      }
    ]);
    setMessage("");
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView>
        <Text style={styles.logo}>ABUYA AI</Text>
        <Text style={styles.subtitle}>Studio Abuya AI · V0.2</Text>

        <View style={styles.hero}>
          <Text style={styles.heroTitle}>Welcome to Abuya Nexus</Text>
          <Text style={styles.heroText}>
            Five AI systems. One creative studio.
          </Text>
        </View>

        <Text style={styles.heading}>AI WORKSPACES</Text>

        {models.map(([name, type]) => (
          <TouchableOpacity
            key={name}
            style={[
              styles.model,
              selected === name && styles.activeModel
            ]}
            onPress={() => setSelected(name)}
          >
            <View>
              <Text style={styles.modelName}>{name}</Text>
              <Text style={styles.modelType}>AI {type}</Text>
            </View>
            <Text style={styles.arrow}>›</Text>
          </TouchableOpacity>
        ))}

        <Text style={styles.heading}>ABUYA AI CHAT</Text>
        <Text style={styles.selected}>
          Selected workspace: {selected}
        </Text>

        {messages.map((item, index) => (
          <View key={index} style={styles.message}>
            <Text style={styles.sender}>{item.from}</Text>
            <Text style={styles.messageText}>{item.text}</Text>
          </View>
        ))}

        <View style={styles.inputRow}>
          <TextInput
            style={styles.input}
            placeholder="Message Abuya AI..."
            placeholderTextColor="#888"
            value={message}
            onChangeText={setMessage}
          />
          <TouchableOpacity
            style={styles.sendButton}
            onPress={sendMessage}
          >
            <Text style={styles.sendText}>Send</Text>
          </TouchableOpacity>
        </View>

        <Text style={styles.footer}>
          Powered by the Abuya Nexus project
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#10101D",
    padding: 18
  },
  logo: {
    color: "#A78BFA",
    fontSize: 28,
    fontWeight: "bold",
    marginTop: 15
  },
  subtitle: {
    color: "#AAA",
    marginBottom: 20
  },
  hero: {
    backgroundColor: "#292044",
    padding: 22,
    borderRadius: 16,
    marginBottom: 25
  },
  heroTitle: {
    color: "white",
    fontSize: 22,
    fontWeight: "bold"
  },
  heroText: {
    color: "#D2C6FF",
    marginTop: 8
  },
  heading: {
    color: "#A78BFA",
    fontSize: 16,
    fontWeight: "bold",
    marginTop: 15,
    marginBottom: 12
  },
  model: {
    backgroundColor: "#1C1C2C",
    padding: 16,
    borderRadius: 12,
    marginBottom: 10,
    flexDirection: "row",
    justifyContent: "space-between"
  },
  activeModel: {
    borderWidth: 1,
    borderColor: "#A78BFA"
  },
  modelName: {
    color: "white",
    fontWeight: "bold",
    fontSize: 16
  },
  modelType: {
    color: "#AAA",
    marginTop: 4
  },
  arrow: {
    color: "#A78BFA",
    fontSize: 25
  },
  selected: {
    color: "#BBB",
    marginBottom: 12
  },
  message: {
    backgroundColor: "#202033",
    padding: 14,
    borderRadius: 12,
    marginBottom: 10
  },
  sender: {
    color: "#A78BFA",
    fontWeight: "bold",
    marginBottom: 5
  },
  messageText: {
    color: "white",
    lineHeight: 21
  },
  inputRow: {
    flexDirection: "row",
    marginTop: 10,
    marginBottom: 25
  },
  input: {
    flex: 1,
    backgroundColor: "#252538",
    color: "white",
    padding: 13,
    borderRadius: 10
  },
  sendButton: {
    backgroundColor: "#7653D6",
    padding: 14,
    borderRadius: 10,
    marginLeft: 8,
    justifyContent: "center"
  },
  sendText: {
    color: "white",
    fontWeight: "bold"
  },
  footer: {
    color: "#777",
    textAlign: "center",
    marginBottom: 25
  }
});
