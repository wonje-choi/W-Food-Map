import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public regions: any[] = [];
    public categories: any[] = [];
    public selectedRegion: string = '';
    public selectedCategories: string[] = [];
    public radius: number = 0;
    public keyword: string = '';
    public groupOnly: boolean = false;
    public parkingOnly: boolean = false;
    public openNow: boolean = false;
    public minRating: number = 0;
    public priceMin: number = 0;
    public priceMax: number = 0;
    public trustOnly: boolean = false;
    public orderby: string = 'rating';

    public restaurants: any[] = [];
    public total: number = 0;
    public page: number = 1;
    public selectedRestaurant: any = null;
    public selectedId: string = '';

    public centerLat: number = 37.5665;
    public centerLng: number = 126.9780;

    public favorites: string[] = [];
    public showFavorites: boolean = false;

    public showFilters: boolean = true;
    public showDetail: boolean = false;
    public radiusOptions = [
        { label: '제한 없음', value: 0 },
        { label: '500m', value: 0.5 },
        { label: '1km', value: 1 },
        { label: '3km', value: 3 },
        { label: '5km', value: 5 },
        { label: '10km', value: 10 },
        { label: '50km', value: 50 },
    ];

    // 네이버 외부 검색
    public naverResults: any[] = [];
    public showNaverResults: boolean = false;
    public naverSearching: boolean = false;
    public naverError: string = '';
    public requestNote: string = '';
    public requestSubmitting: boolean = false;

    public async ngOnInit() {
        await this.service.init();
        this.loadFavorites();
        this.restoreFromUrl();
        await this.loadFilters();
        await this.search();
    }

    private loadFavorites() {
        try {
            const stored = localStorage.getItem('restaurant_favorites');
            this.favorites = stored ? JSON.parse(stored) : [];
        } catch { this.favorites = []; }
    }

    private saveFavorites() {
        localStorage.setItem('restaurant_favorites', JSON.stringify(this.favorites));
    }

    public async toggleFavorite(id: string) {
        const idx = this.favorites.indexOf(id);
        if (idx >= 0) this.favorites.splice(idx, 1);
        else this.favorites.push(id);
        this.saveFavorites();
        await this.service.render();
    }

    public isFavorite(id: string) {
        return this.favorites.includes(id);
    }

    private restoreFromUrl() {
        const params = new URLSearchParams(location.search);
        if (params.get('region')) this.selectedRegion = params.get('region')!;
        if (params.get('category')) this.selectedCategories = params.get('category')!.split(',');
        if (params.get('radius')) this.radius = parseFloat(params.get('radius')!);
        if (params.get('keyword')) this.keyword = params.get('keyword')!;
        if (params.get('group') === '1') this.groupOnly = true;
        if (params.get('parking') === '1') this.parkingOnly = true;
        if (params.get('open') === '1') this.openNow = true;
        if (params.get('rating')) this.minRating = parseFloat(params.get('rating')!);
        if (params.get('price_min')) this.priceMin = parseInt(params.get('price_min')!);
        if (params.get('price_max')) this.priceMax = parseInt(params.get('price_max')!);
        if (params.get('trust') === '1') this.trustOnly = true;
        if (params.get('rid')) {
            setTimeout(() => this.loadDetail(params.get('rid')!), 500);
        }
    }

    private updateUrl() {
        const params = new URLSearchParams();
        if (this.selectedRegion) params.set('region', this.selectedRegion);
        if (this.selectedCategories.length) params.set('category', this.selectedCategories.join(','));
        if (this.radius) params.set('radius', String(this.radius));
        if (this.keyword) params.set('keyword', this.keyword);
        if (this.groupOnly) params.set('group', '1');
        if (this.parkingOnly) params.set('parking', '1');
        if (this.openNow) params.set('open', '1');
        if (this.minRating > 0) params.set('rating', String(this.minRating));
        if (this.priceMin > 0) params.set('price_min', String(this.priceMin));
        if (this.priceMax > 0) params.set('price_max', String(this.priceMax));
        if (this.trustOnly) params.set('trust', '1');
        if (this.selectedId) params.set('rid', this.selectedId);
        const qs = params.toString();
        const url = qs ? `/?${qs}` : '/';
        history.replaceState(null, '', url);
    }

    public async loadFilters() {
        let { code, data } = await wiz.call("regions");
        if (code === 200) this.regions = data.rows || [];
        let res2 = await wiz.call("categories");
        if (res2.code === 200) this.categories = res2.data.rows || [];
        await this.service.render();
    }

    public async toggleCategory(id: string) {
        const idx = this.selectedCategories.indexOf(id);
        if (idx >= 0) this.selectedCategories.splice(idx, 1);
        else this.selectedCategories.push(id);
        await this.service.render();
    }

    public async search() {
        this.page = 1;
        this.showFavorites = false;
        this.showNaverResults = false;
        this.naverResults = [];

        const region = this.regions.find(r => r.id === this.selectedRegion);
        let lat = this.centerLat, lng = this.centerLng;
        if (region) { lat = region.lat; lng = region.lng; this.centerLat = lat; this.centerLng = lng; }

        let { code, data } = await wiz.call("search", {
            category_id: this.selectedCategories.join(','),
            region_lat: lat,
            region_lng: lng,
            radius: this.radius,
            keyword: this.keyword,
            group_only: this.groupOnly ? '1' : '',
            parking_only: this.parkingOnly ? '1' : '',
            open_now: this.openNow ? '1' : '',
            min_rating: this.minRating,
            price_min: this.priceMin,
            price_max: this.priceMax,
            trust_only: this.trustOnly ? '1' : '',
            orderby: this.orderby,
            page: this.page,
            dump: 50
        });

        if (code === 200) {
            this.restaurants = data.rows || [];
            this.total = data.total || 0;
        }
        this.updateUrl();
        await this.service.render();

        // 검색 결과 0이고 키워드가 있으면 자동 네이버 검색
        if (this.total === 0 && this.keyword && this.keyword.trim()) {
            await this.naverSearch();
        }
    }

    public async naverSearch() {
        if (!this.keyword || !this.keyword.trim()) return;
        this.naverSearching = true;
        this.showNaverResults = true;
        this.naverError = '';
        await this.service.render();

        let { code, data } = await wiz.call("naver_search", { keyword: this.keyword });
        this.naverSearching = false;
        if (code === 200) {
            this.naverResults = data.rows || [];
        } else {
            this.naverResults = [];
            this.naverError = data?.message || '네이버 검색에 실패했습니다.';
        }
        await this.service.render();
    }

    public async submitRequest(item: any) {
        this.requestSubmitting = true;
        await this.service.render();

        let { code, data } = await wiz.call("create_request", {
            name: item.name,
            address: item.address,
            lat: item.lat,
            lng: item.lng,
            phone: item.phone,
            category_id: item.category_id || '',
            naver_place_id: item.naver_place_id || '',
            description: item.description || '',
            requester_note: this.requestNote,
            naver_data: JSON.stringify(item)
        });

        this.requestSubmitting = false;
        if (code === 200) {
            item._requested = true;
            await this.service.modal.show({ title: '등록 요청 완료', message: `'${item.name}' 등록 요청이 접수되었습니다. 관리자 승인 후 지도에 표시됩니다.`, cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
        } else {
            await this.service.modal.show({ title: '요청 실패', message: data?.message || '등록 요청에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
        }
        await this.service.render();
    }

    public async showFavoriteList() {
        this.showFavorites = true;
        this.showNaverResults = false;
        if (!this.favorites.length) {
            this.restaurants = [];
            this.total = 0;
            await this.service.render();
            return;
        }
        let { code, data } = await wiz.call("favorites", { ids: this.favorites.join(',') });
        if (code === 200) {
            this.restaurants = data.rows || [];
            this.total = this.restaurants.length;
        }
        await this.service.render();
    }

    public async recommend() {
        this.showNaverResults = false;
        let { code, data } = await wiz.call("recommend", {
            lat: this.centerLat,
            lng: this.centerLng,
            radius: this.radius || 3
        });
        if (code === 200) {
            this.restaurants = data.rows || [];
            this.total = this.restaurants.length;
        }
        await this.service.render();
    }

    public async onMarkerClick(r: any) {
        await this.loadDetail(r.id);
    }

    public async selectRestaurant(r: any) {
        await this.loadDetail(r.id);
    }

    public async loadDetail(id: string) {
        this.selectedId = id;
        let { code, data } = await wiz.call("detail", { id: id });
        if (code === 200) {
            this.selectedRestaurant = data;
            this.showDetail = true;
        }
        this.updateUrl();
        await this.service.render();
    }

    public async closeDetail() {
        this.showDetail = false;
        this.selectedRestaurant = null;
        this.selectedId = '';
        this.updateUrl();
        await this.service.render();
    }

    public getBusinessStatusLabel(status: string) {
        const map: any = { open: '영업 중', closed: '영업 종료', break: '준비 중', unknown: '확인 불가' };
        return map[status] || '확인 불가';
    }

    public getBusinessStatusColor(status: string) {
        const map: any = { open: 'bg-green-100 text-green-700', closed: 'bg-red-100 text-red-700', break: 'bg-yellow-100 text-yellow-700', unknown: 'bg-gray-100 text-gray-500' };
        return map[status] || 'bg-gray-100 text-gray-500';
    }

    public getTrustLabel(score: number) {
        if (score < 0) return '평가 불가';
        if (score >= 80) return '높음';
        if (score >= 50) return '보통';
        return '낮음';
    }

    public getTrustColor(score: number) {
        if (score < 0) return 'bg-gray-100 text-gray-500';
        if (score >= 80) return 'bg-green-100 text-green-700';
        if (score >= 50) return 'bg-yellow-100 text-yellow-700';
        return 'bg-red-100 text-red-700';
    }

    public getPriceLabel(r: any) {
        const min = r.min_price || 0;
        const max = r.max_price || 0;
        if (min === 0 && max === 0) return '';
        if (min > 0 && max > 0) return `${min.toLocaleString()}~${max.toLocaleString()}원`;
        if (max > 0) return `~${max.toLocaleString()}원`;
        return `${min.toLocaleString()}원~`;
    }

    public isNew(r: any) {
        if (!r.created) return false;
        const created = new Date(r.created);
        const now = new Date();
        const diffDays = (now.getTime() - created.getTime()) / (1000 * 60 * 60 * 24);
        return diffDays <= 7 && (r.review_count || 0) <= 30;
    }

    public openNaverDirection(r: any) {
        const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
        if (isMobile) {
            const nmapUrl = `nmap://route/transit?dlat=${r.lat}&dlng=${r.lng}&dname=${encodeURIComponent(r.name)}&appname=restaurant-map`;
            const webUrl = `https://map.naver.com/v5/directions/-/${r.lng},${r.lat},${encodeURIComponent(r.name)}/-/transit?c=${r.lng},${r.lat},15,0,0,0,dh`;
            const timeout = setTimeout(() => { window.open(webUrl, '_blank'); }, 1500);
            window.location.href = nmapUrl;
            window.addEventListener('pagehide', () => clearTimeout(timeout), { once: true });
        } else {
            const url = `https://map.naver.com/v5/directions/-/${r.lng},${r.lat},${encodeURIComponent(r.name)}/-/transit?c=${r.lng},${r.lat},15,0,0,0,dh`;
            window.open(url, '_blank');
        }
    }

    public async shareUrl() {
        const url = location.href;
        try {
            await navigator.clipboard.writeText(url);
            await this.service.modal.show({ title: '공유', message: 'URL이 클립보드에 복사되었습니다.', cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
        } catch {
            await this.service.modal.show({ title: '공유', message: url, cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
        }
    }

    public async resetFilters() {
        this.selectedRegion = '';
        this.selectedCategories = [];
        this.radius = 0;
        this.keyword = '';
        this.groupOnly = false;
        this.parkingOnly = false;
        this.openNow = false;
        this.minRating = 0;
        this.priceMin = 0;
        this.priceMax = 0;
        this.trustOnly = false;
        this.orderby = 'rating';
        this.showNaverResults = false;
        this.naverResults = [];
        await this.search();
    }
}
