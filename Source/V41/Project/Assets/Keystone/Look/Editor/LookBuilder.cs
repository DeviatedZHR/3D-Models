#if UNITY_EDITOR
using System;
using System.IO;
using System.Globalization;
using System.Linq;
using System.Collections.Generic;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Keystone41
{
    /// <summary>Editor-only. A single 64-row source table drives both style banks.</summary>
    public static class LookBuilder
    {
        const string Base="Assets/Keystone/Look";
        const string Source="Assets/Keystone/Source";
        const string Tex=Source+"/Textures/";
        [Serializable] sealed class Data { public Row[] entries; }
        [Serializable] sealed class Row
        {
            public int id, family, queue;
            public string slot;
            public float band, rim, sheen, edge;
        }
        static Data Profiles()
        {
            var d=JsonUtility.FromJson<Data>(File.ReadAllText(Base+"/Profiles.json"));
            if(d==null || d.entries==null || d.entries.Length!=64)
                throw new InvalidDataException("Expected 64 K41 rows");
            return d;
        }
        static float Number(string s) => float.Parse(s,CultureInfo.InvariantCulture);
        static string PathOf(bool toon,string slot) => Base+(toon?"/Toon/":"/Basic/")+slot+".mat";

        static Dictionary<string,Texture2D> PrepareTextures()
        {
            var result=new Dictionary<string,Texture2D>(StringComparer.Ordinal);
            foreach(string name in new [] {"Material_upper_body.png","Material_lower_body.png","FaceNeutral.png",
                                           "Iris.png","FaceSDF.png","HairSample.png","T_actor_endminf_face_01_D.png"})
            {
                string path=Tex+name;
                var ti=AssetImporter.GetAtPath(path) as TextureImporter;
                if(ti==null)throw new FileNotFoundException(path);
                int edge=name.StartsWith("Material_",StringComparison.Ordinal)?4096:
                      (name=="Iris.png"||name=="HairSample.png"?512:1024);
                bool srgb=name!="FaceSDF.png";
                if(ti.textureType!=TextureImporterType.Default || ti.sRGBTexture!=srgb ||
                   ti.wrapMode!=TextureWrapMode.Clamp || ti.maxTextureSize!=edge ||
                   ti.textureCompression!=TextureImporterCompression.Uncompressed ||
                   !ti.mipmapEnabled || ti.anisoLevel!=4 || ti.filterMode!=FilterMode.Trilinear ||
                   ti.alphaSource!=TextureImporterAlphaSource.None)
                {
                    ti.textureType=TextureImporterType.Default;
                    ti.sRGBTexture=srgb;
                    ti.wrapMode=TextureWrapMode.Clamp;
                    ti.maxTextureSize=edge;
                    ti.textureCompression=TextureImporterCompression.Uncompressed;
                    ti.mipmapEnabled=true;
                    ti.anisoLevel=4;
                    ti.filterMode=FilterMode.Trilinear;
                    ti.alphaSource=TextureImporterAlphaSource.None;
                    ti.SaveAndReimport();
                }
                var tx=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
                if(!tx || tx.width!=edge || tx.height!=edge)
                    throw new InvalidDataException("Texture dimensions or platform override "+path);
                result.Add(name,tx);
            }
            return result;
        }

        [MenuItem("Tools/Keystone 41/Rebuild material banks")]
        public static void Build()
        {
            var shader=AssetDatabase.LoadAssetAtPath<Shader>(Base+"/Keystone41.shader");
            if(!shader || ShaderUtil.ShaderHasError(shader))
                throw new InvalidOperationException("Keystone41/Character shader missing or has errors");
            var t=PrepareTextures();
            var rows=Profiles().entries;
            string[] csv=File.ReadAllLines(Source+"/Materials.csv",Encoding.UTF8);
            if(csv.Length!=65)throw new InvalidDataException("Materials.csv expected 64 material rows");
            for(int i=0;i<rows.Length;i++)
            {
                var r=rows[i];
                // V40's eight fields contain no embedded commas. Reject changed schema.
                var fields=csv[i+1].Split(',');
                if(fields.Length!=8 || fields[0]!=r.slot || i!=r.id || !r.slot.EndsWith("_"+fields[2],StringComparison.Ordinal))
                    throw new InvalidDataException("Material table differs from V40 at "+i);
                bool wing=r.family==9;
                bool map=fields[3].Length>0;
                if(!ColorUtility.TryParseHtmlString("#"+(map?"FFFFFF":fields[4]),out var color))
                    throw new InvalidDataException("Tint "+r.slot);
                color.a=wing?Number(fields[7]):1f;
                for(int s=0;s<2;s++)
                {
                    string path=PathOf(s==1,r.slot);
                    var m=AssetDatabase.LoadAssetAtPath<Material>(path);
                    if(!m) {m=new Material(shader);AssetDatabase.CreateAsset(m,path);}
                    m.name=r.slot; m.shader=shader;
                    m.SetTexture("_BaseMap",map?t[fields[3]]:null);
                    m.SetTexture("_FaceMap",r.family==2?t["FaceSDF.png"]:null);
                    m.SetColor("_BaseColor",color);
                    m.SetFloat("_Slot",i);
                    m.SetFloat("_Style",s);
                    m.SetFloat("_Family",r.family);
                    m.SetFloat("_FaceMix",.67f);
                    m.SetFloat("_OutlinePx",.22f);
                    m.SetFloat("_Band",r.band);
                    m.SetFloat("_Rim",r.rim);
                    m.SetFloat("_Edge",r.edge);
                    m.SetFloat("_Sheen",r.sheen);
                    m.SetFloat("_Metallic",Number(fields[5]));
                    m.SetFloat("_Roughness",Number(fields[6]));
                    m.SetFloat("_Cull",(float)(r.family==11?CullMode.Front:CullMode.Off));
                    m.SetFloat("_Source",(float)(wing?BlendMode.SrcAlpha:BlendMode.One));
                    m.SetFloat("_Destination",(float)(wing?BlendMode.OneMinusSrcAlpha:BlendMode.Zero));
                    m.SetFloat("_Write",wing?0f:1f);
                    m.SetOverrideTag("RenderType",wing?"Transparent":"Opaque");
                    m.renderQueue=r.queue;
                    EditorUtility.SetDirty(m);
                }
            }
            AssetDatabase.SaveAssets();
            // Re-read the saved resources. Reject a missing map even when the shader has a white fallback.
            foreach(var r in rows)
            {
                var cols=csv[r.id+1].Split(',');
                foreach(bool toon in new []{false,true})
                {
                    var mat=AssetDatabase.LoadAssetAtPath<Material>(PathOf(toon,r.slot));
                    if(!mat || mat.shader!=shader || mat.name!=r.slot ||
                       mat.GetFloat("_Style")!=(toon?1f:0f) || mat.GetFloat("_Slot")!=r.id ||
                       mat.GetFloat("_Family")!=r.family || mat.renderQueue!=r.queue ||
                       (cols[3].Length>0 && mat.GetTexture("_BaseMap")!=t[cols[3]]) ||
                       (r.family==2 && mat.GetTexture("_FaceMap")!=t["FaceSDF.png"]))
                        throw new InvalidDataException("Check "+PathOf(toon,r.slot));
                }
            }
        }

        // All calibration points come from the bind matrices. No assumption about imported
        // Euler pre-rotations, current root motion, animation frame or unit conversion.
        static void Calibrate(GameObject root,LookSwitch target,LookSwitch.Entry[] slots)
        {
            var rest=new Dictionary<string,Matrix4x4>(StringComparer.Ordinal);
            Transform head=null;
            foreach(var renderer in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var bones=renderer.bones;
                if(!renderer.sharedMesh)continue;
                var mat=renderer.sharedMesh.bindposes;
                for(int j=0;j<Math.Min(bones.Length,mat.Length);j++)
                {
                    Transform b=bones[j];
                    if(!b || rest.ContainsKey(b.name)) continue;
                    if(b.name=="DEF-Head") head=b;
                    rest.Add(b.name,renderer.transform.localToWorldMatrix*mat[j].inverse);
                }
            }
            if(!head)throw new InvalidDataException("Keystone requires a DEF-Head skinned transform");
            Vector3 At(string k) => rest[k].MultiplyPoint3x4(Vector3.zero);
            var a=At("DEF-UpperArm_1.L");var b0=At("DEF-UpperArm_1.R");
            var h=At("DEF-Head");
            var v=h-At("DEF-Spine");
            var w=h-(a+b0)*.5f;
            // Blender rest deltas in YZ: v = (.022795, .540543), w = (-.017115, .123348).
            // Combining them removes sagittal bias; the second combination points anteriorly.
            Vector3 x=(a-b0).normalized;
            Vector3 z=Vector3.ProjectOnPlane(v+1.33188f*w,x).normalized;
            Vector3 front=Vector3.ProjectOnPlane(Vector3.ProjectOnPlane(w-.22819f*v,x),z).normalized;
            if(front.sqrMagnitude<.9f || x.sqrMagnitude<.9f || z.sqrMagnitude<.9f)
                throw new InvalidDataException("Degenerate head axes");
            float scale=Vector3.Dot(v,z)/.540543f;
            Matrix4x4 inv=rest["DEF-Head"].inverse;
            target.Configure(slots,head,inv.MultiplyVector(x),inv.MultiplyVector(z),inv.MultiplyVector(front),scale);
        }

        public static void Bind(GameObject root)
        {
            if(!root)throw new ArgumentNullException(nameof(root));
            var rows=Profiles().entries;
            var names=rows.ToDictionary(r=>r.slot,StringComparer.Ordinal);
            var list=new List<LookSwitch.Entry>();
            var used=new HashSet<string>(StringComparer.Ordinal);
            var basic=new Dictionary<string,Material>();var toon=new Dictionary<string,Material>();
            foreach(var r in rows)
            {
                var a=AssetDatabase.LoadAssetAtPath<Material>(PathOf(false,r.slot));
                var b=AssetDatabase.LoadAssetAtPath<Material>(PathOf(true,r.slot));
                if(!a||!b)throw new InvalidDataException("Rebuild material banks first: "+r.slot);
                basic.Add(r.slot,a);toon.Add(r.slot,b);
            }
            foreach(var renderer in root.GetComponentsInChildren<Renderer>(true))
            {
                if(!renderer.name.StartsWith("Game_",StringComparison.Ordinal))continue;
                var slots=renderer.sharedMaterials;
                // Game_0970 carries two unused source slots. Unity may compact the empty submeshes.
                if(renderer is SkinnedMeshRenderer skin && skin.sharedMesh && slots.Length<skin.sharedMesh.subMeshCount)
                    throw new InvalidDataException("Unexpected number of submesh materials on "+renderer.name);
                var entry=new LookSwitch.Entry {target=renderer,basic=new Material[slots.Length],toon=new Material[slots.Length]};
                for(int i=0;i<slots.Length;i++)
                {
                    var n=slots[i]?slots[i].name:"";
                    if(!names.TryGetValue(n,out var r))
                        throw new InvalidDataException("Missing source slot "+renderer.name+" / "+i+" ["+n+"]. Import material names from FBX.");
                    used.Add(n);
                    entry.basic[i]=basic[n];
                    entry.toon[i]=toon[n];
                    if(r.family==2 || r.family==3 || r.family==4)entry.usesHead=true;
                }
                list.Add(entry);
            }
            if(list.Count!=131 || used.Count!=64)
                throw new InvalidDataException("Expected 131 Keystone meshes and 64 named materials. Found "+list.Count+" / "+used.Count+
                    ". Missing "+String.Join(", ",names.Keys.Where(n=>!used.Contains(n))));
            var sw=root.GetComponent<LookSwitch>();
            if(!sw)sw=root.AddComponent<LookSwitch>();
            Calibrate(root,sw,list.ToArray());
            EditorUtility.SetDirty(sw);
        }
    }
}
#endif
