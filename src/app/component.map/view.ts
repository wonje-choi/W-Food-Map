import { OnInit, OnDestroy, AfterViewInit, Input, Output, EventEmitter, ElementRef, ViewChild, SimpleChanges, OnChanges } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

declare var naver: any;

export class Component implements OnInit, OnDestroy, OnChanges, AfterViewInit {
    @ViewChild('mapContainer') mapContainer: ElementRef;
    @Input() restaurants: any[] = [];
    @Input() selectedId: string = '';
    @Input() centerLat: number = 37.5665;
    @Input() centerLng: number = 126.9780;
    @Input() radius: number = 0;
    @Input() favorites: string[] = [];
    @Output() markerClick = new EventEmitter<any>();

    constructor(public service: Service) { }

    public map: any = null;
    public markers: any[] = [];
    public infoWindow: any = null;
    public circle: any = null;
    private initRetryCount: number = 0;
    private readonly MAX_RETRY: number = 20;

    public async ngOnInit() {
        await this.service.init();
    }

    ngAfterViewInit() {
        this.initMap();
    }

    ngOnDestroy() {
        this.clearMarkers();
        if (this.circle) this.circle.setMap(null);
    }

    ngOnChanges(changes: SimpleChanges) {
        if (changes['restaurants'] && this.map) {
            this.updateMarkers();
        }
        if (changes['selectedId'] && this.map) {
            this.highlightMarker(this.selectedId);
        }
        if (changes['centerLat'] || changes['centerLng']) {
            if (this.map && this.centerLat && this.centerLng) {
                this.map.setCenter(new naver.maps.LatLng(this.centerLat, this.centerLng));
            }
        }
        if (changes['radius'] && this.map) {
            this.updateCircle();
        }
    }

    private initMap() {
        if (!this.mapContainer || !this.mapContainer.nativeElement) {
            if (this.initRetryCount < this.MAX_RETRY) {
                this.initRetryCount++;
                setTimeout(() => this.initMap(), 300);
            }
            return;
        }
        if (typeof naver === 'undefined' || !naver.maps) {
            if (this.initRetryCount < this.MAX_RETRY) {
                this.initRetryCount++;
                setTimeout(() => this.initMap(), 500);
            }
            return;
        }
        const mapOptions = {
            center: new naver.maps.LatLng(this.centerLat, this.centerLng),
            zoom: 13,
            zoomControl: true,
            zoomControlOptions: {
                position: naver.maps.Position.TOP_RIGHT
            }
        };
        this.map = new naver.maps.Map(this.mapContainer.nativeElement, mapOptions);
        this.infoWindow = new naver.maps.InfoWindow({ content: '' });

        // 컨테이너 크기 안정화 후 autoResize
        setTimeout(() => {
            if (this.map) {
                this.map.autoResize();
            }
        }, 200);

        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition((pos) => {
                const lat = pos.coords.latitude;
                const lng = pos.coords.longitude;
                this.map.setCenter(new naver.maps.LatLng(lat, lng));
            });
        }

        this.updateMarkers();
        this.updateCircle();
    }

    private clearMarkers() {
        for (const m of this.markers) {
            m.setMap(null);
        }
        this.markers = [];
    }

    private updateMarkers() {
        this.clearMarkers();
        if (!this.map) return;
        const bounds = new naver.maps.LatLngBounds(
            new naver.maps.LatLng(90, 180),
            new naver.maps.LatLng(-90, -180)
        );

        for (const r of this.restaurants) {
            if (!r.lat || !r.lng) continue;
            const pos = new naver.maps.LatLng(r.lat, r.lng);
            bounds.extend(pos);

            const isFav = this.favorites.includes(r.id);
            const isSelected = r.id === this.selectedId;
            const icon = this.getMarkerIcon(r, isFav, isSelected);

            const marker = new naver.maps.Marker({
                position: pos,
                map: this.map,
                icon: icon,
                title: r.name
            });

            naver.maps.Event.addListener(marker, 'click', () => {
                this.markerClick.emit(r);
            });

            (marker as any)._restaurantId = r.id;
            this.markers.push(marker);
        }

        if (this.restaurants.length > 0) {
            this.map.fitBounds(bounds, { top: 50, right: 50, bottom: 50, left: 50 });
        }
    }

    private getMarkerIcon(r: any, isFav: boolean, isSelected: boolean): any {
        let color = '#EF4444';
        let size = 28;
        if (r.business_status === 'open') color = '#22C55E';
        else if (r.business_status === 'break') color = '#F59E0B';
        else if (r.business_status === 'unknown') color = '#9CA3AF';

        if (isSelected) { size = 36; }
        if (isFav) {
            return {
                content: `<div style="width:${size}px;height:${size}px;display:flex;align-items:center;justify-content:center;font-size:${size - 8}px;filter:drop-shadow(0 1px 2px rgba(0,0,0,0.3));">⭐</div>`,
                anchor: new naver.maps.Point(size / 2, size / 2)
            };
        }

        return {
            content: `<div style="width:${size}px;height:${size}px;background:${color};border:2px solid white;border-radius:50%;box-shadow:0 2px 6px rgba(0,0,0,0.3);${isSelected ? 'transform:scale(1.2);' : ''}"></div>`,
            anchor: new naver.maps.Point(size / 2, size / 2)
        };
    }

    private highlightMarker(id: string) {
        for (const marker of this.markers) {
            const rid = (marker as any)._restaurantId;
            const r = this.restaurants.find(x => x.id === rid);
            if (!r) continue;
            const isFav = this.favorites.includes(rid);
            const isSelected = rid === id;
            marker.setIcon(this.getMarkerIcon(r, isFav, isSelected));
        }
        if (id) {
            const r = this.restaurants.find(x => x.id === id);
            if (r && r.lat && r.lng) {
                this.map.panTo(new naver.maps.LatLng(r.lat, r.lng));
            }
        }
    }

    private updateCircle() {
        if (this.circle) {
            this.circle.setMap(null);
            this.circle = null;
        }
        if (!this.map || !this.radius || this.radius <= 0) return;
        this.circle = new naver.maps.Circle({
            map: this.map,
            center: new naver.maps.LatLng(this.centerLat, this.centerLng),
            radius: this.radius * 1000,
            strokeColor: '#4F46E5',
            strokeOpacity: 0.3,
            strokeWeight: 2,
            fillColor: '#4F46E5',
            fillOpacity: 0.05
        });
    }
}
