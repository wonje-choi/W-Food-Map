import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public reviews: any[] = [];
    public total: number = 0;
    public page: number = 1;
    public dump: number = 20;
    public keyword: string = '';
    public adFilter: string = '';
    public sourceFilter: string = '';
    public stats: any = { total: 0, ad_count: 0, normal_count: 0 };

    public selectedReview: any = null;
    public showDetail: boolean = false;

    public async ngOnInit() {
        await this.service.init();
        await this.loadStats();
        await this.load();
    }

    public async loadStats() {
        let { code, data } = await wiz.call("stats");
        if (code === 200) {
            this.stats = {
                total: data.total || 0,
                ad_count: data.ad_count || 0,
                normal_count: data.normal_count || 0
            };
        }
        await this.service.render();
    }

    public async load() {
        let { code, data } = await wiz.call("list", {
            page: this.page,
            dump: this.dump,
            keyword: this.keyword,
            ad_filter: this.adFilter,
            source_filter: this.sourceFilter
        });
        if (code === 200) {
            this.reviews = data.rows || [];
            this.total = data.total || 0;
        }
        await this.service.render();
    }

    public async search() {
        this.page = 1;
        await this.load();
    }

    public async setAdFilter(val: string) {
        this.adFilter = val;
        this.page = 1;
        await this.load();
    }

    public async setSourceFilter(val: string) {
        this.sourceFilter = val;
        this.page = 1;
        await this.load();
    }

    public async openDetail(review: any) {
        let { code, data } = await wiz.call("get", { id: review.id });
        if (code === 200) {
            this.selectedReview = data.data || data;
            this.showDetail = true;
        }
        await this.service.render();
    }

    public async closeDetail() {
        this.showDetail = false;
        this.selectedReview = null;
        await this.service.render();
    }

    public async toggleAd(review: any, event?: any) {
        if (event) event.stopPropagation();
        let { code, data } = await wiz.call("toggle_ad", { id: review.id });
        if (code === 200) {
            review.is_ad = data.is_ad;
            await this.loadStats();
            await this.service.render();
        }
    }

    public async deleteReview(review: any, event?: any) {
        if (event) event.stopPropagation();
        let res = await this.service.modal.show({
            title: '삭제 확인',
            message: `이 리뷰를 삭제하시겠습니까?`,
            action: '삭제',
            status: 'error',
            actionBtn: 'error'
        });
        if (!res) return;

        let { code } = await wiz.call("delete", { id: review.id });
        if (code === 200) {
            await this.loadStats();
            await this.load();
        }
    }

    public async prevPage() {
        if (this.page > 1) { this.page--; await this.load(); }
    }

    public async nextPage() {
        if (this.page * this.dump < this.total) { this.page++; await this.load(); }
    }

    public formatDate(dt: string) {
        if (!dt) return '';
        return dt.substring(0, 16).replace('T', ' ');
    }

    public truncate(text: string, len: number = 60) {
        if (!text) return '';
        return text.length > len ? text.substring(0, len) + '...' : text;
    }

    public getAdPercent() {
        if (this.stats.total === 0) return '0';
        return ((this.stats.ad_count / this.stats.total) * 100).toFixed(1);
    }
}
