import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public reviews: any[] = [];
    public total: number = 0;
    public page: number = 1;
    public dump: number = 20;
    public keyword: string = '';
    public showAll: boolean = false;
    public stats: any = { total: 0, ad_count: 0, ratio: 0, top_ad_restaurants: [] };

    public selectedIds: Set<string> = new Set();
    public selectAll: boolean = false;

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
                ratio: data.ratio || 0,
                top_ad_restaurants: data.top_ad_restaurants || []
            };
        }
        await this.service.render();
    }

    public async load() {
        let { code, data } = await wiz.call("list", {
            page: this.page,
            dump: this.dump,
            keyword: this.keyword,
            show_all: this.showAll ? 'true' : ''
        });
        if (code === 200) {
            this.reviews = data.rows || [];
            this.total = data.total || 0;
        }
        this.selectedIds.clear();
        this.selectAll = false;
        await this.service.render();
    }

    public async search() {
        this.page = 1;
        await this.load();
    }

    public async toggleShowAll() {
        this.showAll = !this.showAll;
        this.page = 1;
        await this.load();
    }

    public async toggleSelect(id: string) {
        if (this.selectedIds.has(id)) this.selectedIds.delete(id);
        else this.selectedIds.add(id);
        this.selectAll = this.selectedIds.size === this.reviews.length;
        await this.service.render();
    }

    public async toggleSelectAll() {
        this.selectAll = !this.selectAll;
        this.selectedIds.clear();
        if (this.selectAll) {
            for (let r of this.reviews) this.selectedIds.add(r.id);
        }
        await this.service.render();
    }

    public async bulkAction(action: string) {
        if (this.selectedIds.size === 0) return;
        let label = action === 'mark_ad' ? '광고로 지정' : '일반으로 변경';
        let res = await this.service.modal.show({
            title: '일괄 처리',
            message: `선택한 ${this.selectedIds.size}건을 ${label}하시겠습니까?`,
            action: label,
            status: 'warning',
            actionBtn: 'warning'
        });
        if (!res) return;

        let { code } = await wiz.call("bulk_toggle", {
            ids: Array.from(this.selectedIds).join(','),
            action: action
        });
        if (code === 200) {
            await this.loadStats();
            await this.load();
        }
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

    public truncate(text: string, len: number = 50) {
        if (!text) return '';
        return text.length > len ? text.substring(0, len) + '...' : text;
    }
}
