# Voz guia de una toma, con las voces que trae Windows (sin internet). Deja el WAV y un JSON con los visemas y las palabras en segundos.
# powershell -File voz.ps1 -ssml texto.xml -salida C:\...\nombre
param([string]$ssml,[string]$salida)
Add-Type -ReferencedAssemblies System.Speech -TypeDefinition @"
using System; using System.IO; using System.Text; using System.Speech.Synthesis; using System.Speech.AudioFormat; using System.Globalization;
public class Voz { public static void Haz(string t,string s){ var c=CultureInfo.InvariantCulture; var v=new StringBuilder(); var w=new StringBuilder();
 using(var y=new SpeechSynthesizer()){ y.SetOutputToWaveFile(s+".wav",new SpeechAudioFormatInfo(16000,AudioBitsPerSample.Sixteen,AudioChannel.Mono));
 y.VisemeReached+=(o,e)=>{ if(v.Length>0)v.Append(","); v.Append("["+e.AudioPosition.TotalSeconds.ToString("0.000",c)+","+e.Viseme+","+e.Duration.TotalSeconds.ToString("0.000",c)+"]"); };
 y.SpeakProgress+=(o,e)=>{ if(w.Length>0)w.Append(","); w.Append("["+e.AudioPosition.TotalSeconds.ToString("0.000",c)+",\""+e.Text.Replace("\"","")+"\"]"); };
 y.SpeakSsml(t); }
 File.WriteAllText(s+".json","{\"visemas\":["+v+"],\"palabras\":["+w+"]}",new UTF8Encoding(false)); } }
"@
[Voz]::Haz([IO.File]::ReadAllText($ssml,[Text.Encoding]::UTF8),$salida)
