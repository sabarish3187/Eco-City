import {MapContainer,TileLayer,Marker,Popup} from 'react-leaflet';
import L from 'leaflet'; import {API_ORIGIN,type Report} from '../services/api';
const pin=(color:string)=>L.divIcon({className:'eq-pin',html:`<span style="background:${color}"></span>`,iconSize:[22,22],iconAnchor:[11,11]});
export default function MapView({reports}:{reports:Report[]}){return <MapContainer center={[13.0827,80.2707]} zoom={11} scrollWheelZoom className="map">
<TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"/>
{reports.map(r=><Marker key={r.id} position={[r.latitude,r.longitude]} icon={pin(r.priorityLevel==='CRITICAL'?'#e63946':r.priorityLevel==='MODERATE'?'#e29578':'#52796f')}><Popup><b>Report #{r.id} · {r.priorityLevel}</b><p>{r.description}</p><p>Status: {r.status}</p>{r.imagePath&&<img width="180" alt={`Report ${r.id}`} src={`${API_ORIGIN}${r.imagePath}`} />}</Popup></Marker>)}
</MapContainer>
}