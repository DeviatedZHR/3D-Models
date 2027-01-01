using System;
using System.Collections.Generic;
namespace Keystone41 {
 [Serializable] public class TakeSpec {
  public string name;
  public int first,last;
  public int Count => last-first+1;
  public float Length => (last-first)/24f;
  public bool Independent => first>=1301;
 }
 [Serializable] public class TrackSpec { public string renderer,key; public float[] percent; }
 [Serializable] public class MorphSet { public int fps,start; public TakeSpec[] clips; public TrackSpec[] tracks;
  public void Validate(){
   if(fps!=24 || start!=701 || tracks==null || clips==null || clips.Length!=8)throw new InvalidOperationException("Unexpected motion table");
   var names=new HashSet<string>();
   foreach(var t in tracks){
    if(t.percent==null || t.percent.Length!=576 || !names.Add(t.renderer+"/"+t.key))throw new InvalidOperationException("Unresolved track "+t.key);
    foreach(float v in t.percent)if(Single.IsNaN(v)||Single.IsInfinity(v))throw new InvalidOperationException("Nonfinite "+t.key);
   }
   int signed=0;
   foreach(var t in tracks)if(t.key.StartsWith("Fit_",StringComparison.Ordinal))signed++;
   if(signed!=366)throw new InvalidOperationException("Unexpected signed corrective count: "+signed);
   foreach(var c in clips)if(c.Count<=0 || c.first<start || (!c.Independent && c.last>1276))throw new InvalidOperationException("Bad range "+c.name);
   TestSample("Fit_0938_01",736,-100);TestSample("Fit_0538_01",758,-98.693f);TestSample("Fit_0946_00",1057,-100);TestSample("Fit_0538_00",1058,-100);
  }
  public void TestSample(string key,int frame,float target){
   var row=Array.Find(tracks,t=>t.key==key);
   if(row==null || Math.Abs(row.percent[frame-start]-target)>0.02f)throw new InvalidOperationException("Source data mismatch "+key);
  }
  public float[] Slice(TakeSpec c,TrackSpec t) {
   if(c.Independent)return new float[0];
   float[] a=new float[c.Count];Array.Copy(t.percent,c.first-start,a,0,c.Count);return a;
  }
 }
 public static class Names {
  public static string Resolve(IEnumerable<string> paths,string src){
   var all=new List<string>(paths);
   if(all.Contains(src))return src;
   if(String.IsNullOrEmpty(src))throw new InvalidOperationException("No asset root");
   string suffix=src.Substring(src.LastIndexOf('/')+1);
   var hits=all.FindAll(x=>x==suffix || x.EndsWith("/"+suffix,StringComparison.Ordinal));
   if(hits.Count==1)return hits[0];
   throw new InvalidOperationException("Missing or ambiguous binding: "+src);
  }
  public static bool Match(string full,string key){return full==key||full.EndsWith("."+key,StringComparison.Ordinal);}
  public static string Short(string full){return full.Substring(full.LastIndexOf('.')+1);}
 }
}
