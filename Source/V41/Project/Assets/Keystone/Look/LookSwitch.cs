using UnityEngine;

namespace Keystone41
{
    /// <summary>Swaps shared materials without modifying geometry, motion or lighting.</summary>
    [DisallowMultipleComponent, ExecuteAlways, DefaultExecutionOrder(975)]
    public sealed class LookSwitch : MonoBehaviour
    {
        [System.Serializable]
        public sealed class Entry
        {
            public Renderer target;
            public Material[] basic, toon;
            public bool usesHead;
        }

        [SerializeField, HideInInspector] Entry[] sets;
        [SerializeField, HideInInspector] Transform anchor;
        [SerializeField, HideInInspector] Vector3 right, forward, up;
        [SerializeField, HideInInspector] float unitsPerMetre;
        [SerializeField, HideInInspector] bool currentStyle=true;
        MaterialPropertyBlock block;
        static readonly int HeadRight = Shader.PropertyToID("_HeadRight");
        static readonly int HeadForward = Shader.PropertyToID("_HeadForward");
        static readonly int HeadUp = Shader.PropertyToID("_HeadUp");
        static readonly int HeadPivot = Shader.PropertyToID("_HeadPivot");

        public bool Stylized => currentStyle;
        public void Configure(Entry[] materialSets,Transform head,Vector3 rightAxis,Vector3 upAxis,Vector3 frontAxis,float scale)
        {
            sets=materialSets;
            anchor=head;
            right=rightAxis; up=upAxis; forward=frontAxis;
            unitsPerMetre=scale;
            SetStyle(true);
        }

        public void SetStyle(bool stylized)
        {
            currentStyle=stylized;
            if(sets==null)return;
            foreach(var m in sets)
                if(m!=null && m.target) m.target.sharedMaterials=stylized?m.toon:m.basic;
            RefreshHead();
        }

        void OnEnable(){RefreshHead();}
        void LateUpdate(){RefreshHead();}

        // Call explicitly for manual animation sampling outside LateUpdate.
        public void RefreshHead()
        {
            if(!anchor || sets==null) return;
            if(block==null) block=new MaterialPropertyBlock();
            var p=anchor.position;
            var x=anchor.TransformVector(right).normalized;
            var y=anchor.TransformVector(up).normalized;
            var z=anchor.TransformVector(forward).normalized;
            float scale=unitsPerMetre*Mathf.Max(.0001f,anchor.TransformVector(up).magnitude);
            for(int i=0;i<sets.Length;i++)
            {
                var m=sets[i];
                if(m==null || !m.usesHead || !m.target) continue;
                m.target.GetPropertyBlock(block);
                block.SetVector(HeadRight,new Vector4(x.x,x.y,x.z,0));
                block.SetVector(HeadForward,new Vector4(z.x,z.y,z.z,0));
                block.SetVector(HeadUp,new Vector4(y.x,y.y,y.z,0));
                block.SetVector(HeadPivot,new Vector4(p.x,p.y,p.z,1f/scale));
                m.target.SetPropertyBlock(block);
            }
        }
    }
}
